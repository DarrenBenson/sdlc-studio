#!/usr/bin/env python3
"""SDLC Studio deterministic finding filer.

Files a Bug / CR / RFC from an audit (or any) finding: allocate a collision-free ID,
render a STRUCTURED artifact (required sections enforced, so it cannot emit a hollow
stub - the 2nd audit run's lesson), write it, append the index row, and recompute the
index summary counts (reusing reconcile's tested count pass). Deterministic given the
inputs; the caller supplies the rich content.

Subcommands:
  file     Create one artifact (--type bug|cr|rfc) from --title + fields.
  rebuild  Recompute a type's index summary counts from its rows (delegates to reconcile).

Read-only over everything except the new artifact file and its index. Pure stdlib.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import sys
import tempfile
from datetime import date
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import conventions, sdlc_md  # noqa: E402
import next_id  # noqa: E402  (sibling)
import reconcile  # noqa: E402  (sibling - reuse the tested count recompute)
import triage_noise  # noqa: E402  (sibling - v3 triage noise controls; dormant on v2)

# Per-type: workspace dir, filename prefix, index display-id form, default status, and
# the fields a non-hollow artifact must carry (the richness guard). The `status` cell is
# DERIVED from the status vocabulary in `lib.sdlc_md` - the one authority - so the filer and
# the general creator can never disagree about the state a finding is born in.
TYPES = {
    "bug": {"dir": "bugs", "prefix": "BG", "disp": "BG{n:04d}",
            "status": sdlc_md.create_status("bug"),
            "required": ("severity", "summary", "steps", "fix")},
    # A CR is a REQUEST: what is asked and how urgently. Its type, impact, criteria, size and
    # `Affects` are written when supplied, and never invented when not.
    "cr": {"dir": "change-requests", "prefix": "CR", "disp": "CR-{n:04d}",
           "status": sdlc_md.create_status("cr"),
           "required": ("priority", "summary")},
    "rfc": {"dir": "rfcs", "prefix": "RFC", "disp": "RFC-{n:04d}",
            "status": sdlc_md.create_status("rfc"),
            "required": ("summary", "options")},
}


# --- The pseudo-Verify refusal (one authority, both creation paths) -------------------------
#
# The types whose canonical `- **Verify:**` lines are parsed and RUN by verify_ac.py are
# `sdlc_md.EXECUTES_VERIFIERS`, the delivery units, and a red run of them refuses the move to
# Done or Fixed. A CR or RFC carries PROSE acceptance criteria - a checklist a human reads.
# Writing a command-shaped `Verify: <cmd>` into that prose mints a check that LOOKS executable
# and is run by nothing, so a wrong command is a permanent false red and a vacuous one (a grep
# that matches unrelated prose) is a false green on an unbuilt feature. The creators refuse to
# write one; the validator warns about one already on disk in an open CR or RFC.
#
# MATCHED (refused): a `Verify:` / `**Verify:**` lead-in whose tail, once its wrapping backticks,
# quotes and bold markers are stripped, is command-shaped - it opens with a shell/tool verb
# (`rg -q x`, `test -f x`, `python3 -m unittest`, `./install.sh`), or it carries a shell operator
# (`&&`, `||`, `$(...)`, a pipe into a command).
#
# LET THROUGH (honest prose): the word verify anywhere in a criterion ("Verify the operator sees
# the banner", "the verifier reports it"), and a `Verify:` lead-in followed by an outcome rather
# than a command ("Verify: the operator sees a red banner naming the file"). The target is the
# command shape, not the word.
_VERIFY_LEAD_RE = re.compile(r"\bverif(?:y|ies|ied)\s*:\s*(\S[^\n]*)", re.I)
# Verbs that are commands and nothing else: leading one of these IS the command shape.
_TOOL_VERBS = frozenset("""
    rg ripgrep grep egrep fgrep ag ack pytest py.test tox python python3 npm npx pnpm yarn
    node deno bash zsh fish jq yq curl wget xargs cargo cmake mvn gradle dotnet rake composer
    git gh sed awk docker kubectl terraform ruby php shell sudo printf
""".split())
# Verbs that are also ordinary English ("test that it fails", "make the banner red", "find the
# file"). One of these opens a command only when what FOLLOWS it is command-shaped too: a flag,
# or a path/module argument. Otherwise it is prose, and prose is allowed.
_AMBIGUOUS_VERBS = frozenset("test [ find make go ls cat head tail wc diff sh env echo".split())
_CMD_ARG_RE = re.compile(r"^-{1,2}[A-Za-z]|/|\.(?:py|sh|md|js|ts|json|ya?ml|txt|toml|cfg)\b")
_SHELL_OP_RE = re.compile(r"&&|\|\||\$\(|\|\s*(?:jq|grep|rg|wc|head|tail|sed|awk|xargs)\b")
_WRAPPERS = "`'\"*() \t"


def command_shaped(tail: str) -> bool:
    """True when `tail` reads as a command rather than an outcome.

    Command-shaped: it opens with a tool verb (`rg -q x`, `python3 -m unittest ...`), or with a
    `./path` invocation, or with an English-ambiguous verb whose next token is itself
    command-shaped (`test -f x`, `find src/ -name ...`), or it carries a shell operator
    (`&&`, `||`, `$(...)`, a pipe into a command). Everything else - including a sentence that
    merely opens with the word `test` or `make` - is prose, and prose is what a CR/bug criterion
    is supposed to be."""
    t = tail.strip().strip(_WRAPPERS).strip()
    t = re.sub(r"^!\s*", "", t)  # a negated command (`! rg -q x`) is still a command
    if not t:
        return False
    tokens = t.split()
    first = tokens[0]
    if first in _TOOL_VERBS or re.match(r"^\.{0,2}/\S", first):
        return True
    if first in _AMBIGUOUS_VERBS and len(tokens) > 1 and _CMD_ARG_RE.search(tokens[1]):
        return True
    return bool(_SHELL_OP_RE.search(t))


def pseudo_verify(text: str) -> str | None:
    """The command-shaped pseudo-`Verify:` in one acceptance criterion, or None.

    Returns the offending command so the caller can quote it back - naming the exact string is
    what makes the refusal teachable rather than cryptic."""
    for m in _VERIFY_LEAD_RE.finditer(str(text)):
        tail = m.group(1)
        if command_shaped(tail):
            return tail.strip().strip(_WRAPPERS).strip()
    return None


def check_prose_acs(type_: str, fields: dict) -> None:
    """Refuse, BEFORE any id is allocated or any byte written, a REQUEST's acceptance criterion
    carrying a command-shaped `Verify:`. Called from BOTH creation paths (the finding filer and
    `artifact new` / `artifact batch`), so neither is an escape hatch for the other.

    Stories and BUGS are untouched: both are delivery units whose `Verify:` lines are the real,
    executed thing. This used to refuse a bug's, which left a bug with no executable closure
    path at all - the criteria floor demanded criteria and this refused the one form that could
    prove them. WHICH types is `sdlc_md.executes_verifiers`, the same authority the runner and
    the validator read, so the three cannot drift into contradicting each other again."""
    if type_ not in sdlc_md.FINDING_TYPES or sdlc_md.executes_verifiers(type_):
        return
    items = fields.get("acs")
    if not isinstance(items, (list, tuple)):
        return
    for i, ac in enumerate(items, 1):
        cmd = pseudo_verify(ac)
        if cmd is None:
            continue
        raise ValueError(
            f"{type_} acceptance criterion {i} carries a command-shaped `Verify:` check "
            f"({cmd!r}) - refused.\n"
            f"  Why: nothing runs it. verify_ac executes the canonical `- **Verify:**` lines of "
            f"the types in `sdlc_md.EXECUTES_VERIFIERS` ({', '.join(sdlc_md.EXECUTES_VERIFIERS)}) "
            f"alone. A command written into {type_.upper()} acceptance-criteria prose is "
            f"never executed, so a wrong one is a permanent false red and a loose one is a false "
            f"green - it 'passes' on unrelated prose while the feature does not exist.\n"
            f"  Instead: state the OBSERVABLE outcome - what would have to be true for this "
            f"criterion to hold. Executable proof arrives when the {type_.upper()} is actioned "
            f"into stories, which carry real `- **Verify:**` lines that verify_ac runs and that "
            f"gate them to Done.\n"
            f"  e.g. not 'Verify: rg -qi points sprint.py' but 'sprint.py reads the CR Points "
            f"field and sizes the unit by it, rather than falling back to the flat default'.")


# --- The grooming demand (the filer asks the PLANNER, it does not re-state the rule) ---------
#
# `sprint plan` REFUSES a batch holding an UNGROOMED unit - one that names neither the files it
# will touch (`Affects`) nor a size. A creator that cannot even RECORD `Affects` mints exactly
# that unit every time, and the repair then lands on an operator at plan time: the wrong person,
# at the wrong moment. The author knows which files are involved WHEN THEY FILE. Nobody knows it
# better later.
#
# So the creator asks the planner - not a second copy of the predicate, the predicate itself.
# The body about to be written is handed to `sprint.breakdown`, and whatever IT calls ungroomed
# is what the creator refuses. Two consequences a restated rule would have missed: a value the
# planner's parser cannot read as a file (`--affects everything`) is refused here too, and a
# future third grooming field lands in both ends at once.
#
# The escape is the planner's own, read from the same config key: `sprint.breakdown: judgement`
# makes the gate report instead of block, and an operator who has opted out is not then blocked
# at the creator either. Omission is not an escape - with no config, the fields are demanded.
#
# Scope: a bug - the delivery unit a finding becomes directly. A CR is a REQUEST: `refine`
# decomposes it into an epic and stories, and those carry the size and the footprint, so demanding
# either of the CR refused it when it was noticed or made the author invent a size. An RFC
# settles a design whose files are the OUTPUT of the decision. A story is created by
# decomposition, not filed. Each still records `--affects` and a size when supplied.
GROOMED_TYPES = ("bug",)

# What to hand the author for each gap the gate can name, keyed by the gate's own token.
_GROOM_FLAG = {
    "Affects": ('--affects "path/to/file.py, path/to/test_file.py"  (where the FIX lands, not '
                'where the evidence was read - and a fix arrives with a test)'),
    "Points": (f"--points {'|'.join(str(p) for p in sdlc_md.POINTS_SCALE)}  (the job SIZE of the "
               f"work, RELATIVE to units you have already delivered - a bug's Severity is its "
               f"urgency, a different axis)"),
}


def grooming_gaps(repo_root: Path | str, type_: str, text: str) -> tuple[list[str], bool]:
    """What `sprint plan`'s breakdown gate would find missing on this artefact-to-be that the
    CREATOR could have supplied, and whether the gate is blocking.

    Judged by `sprint.breakdown` itself - the ONE definition of groomed - then narrowed to the
    creation contract by dropping the criteria gaps, which are grooming debt rather than a
    creation defect. Over the exact body
    that is about to be written, as a batch of one. `skip_personas`: a review seat's estimate is
    keyed by an id this artefact does not have yet, so the only size available to it is the one
    the author writes on it, which is precisely what is being asked for."""
    if type_ not in GROOMED_TYPES:
        return [], False
    import sprint  # noqa: PLC0415 - local: the creator borrows the planner's predicate, not its weight
    with tempfile.TemporaryDirectory() as td:
        preview = Path(td) / "preview.md"
        preview.write_text(text, encoding="utf-8")
        bd = sprint.breakdown(repo_root, [{"id": "PREVIEW", "type": type_,
                                           "path": str(preview)}], skip_personas=True)
    if not bd["ungroomed"]:
        return [], bool(bd["blocking"])
    row = bd["ungroomed"][0]
    # CREATION is not PLANNING, and criteria are a GROOMING concern by definition - they are
    # authored after the finding exists, which is why grooming is unpriced work in this model.
    # This module writes what the evidence supports and no more: a criterion derived from the
    # finding's own prose, or, when the evidence is too thin even for that, a stated absence.
    # The planner now (correctly) refuses both shapes. Borrowing that verdict wholesale would
    # make the filer refuse every finding it is capable of writing - including the ones filed
    # mid-review, where capture matters more than polish and where losing the finding is the
    # worse failure. So the creation gate keeps its original contract: the FOOTPRINT (Affects,
    # Points), which the author does know at filing time. The criteria debt is real, it is owed
    # at PLAN time, and `sprint breakdown` is where it is now collected.
    # WHETHER to filter is decided by the reason CODE; WHICH gaps get dropped is still a prose
    # match on a message `sprint` owns. That coupling is real and is stated rather than claimed
    # away: rewording `sprint._AC_MISS` breaks this loudly (44 tests here go red), never
    # silently, which is the property that makes it tolerable rather than a second authority.
    # A NON-criteria gap is still refused here.
    missing = list(row["missing"])
    if row.get("ac_why"):
        missing = [m for m in missing if not m.startswith("Acceptance Criteria")]
    if not missing:
        return [], bool(bd["blocking"])
    return missing, bool(bd["blocking"])


def check_groomed(repo_root: Path | str, type_: str, text: str) -> None:
    """Refuse - BEFORE an id is allocated or a byte written - an artefact `sprint plan` would
    then refuse to PLAN ON ITS FOOTPRINT. Called from BOTH creation paths (the finding filer
    and `artifact new` / `artifact batch`), so neither can mint a unit whose Affects or size
    the other end of the pipeline rejects.

    CRITERIA are deliberately outside this gate. A creator writes what the evidence
    supports and criteria are authored later, at grooming, so `sprint breakdown` is where the
    criteria debt is collected - see `grooming_gaps`.

    Under the recorded opt-out (`sprint.breakdown: judgement`) the creator warns instead of
    refusing, exactly as the gate reports instead of blocking - one decision, honoured at both
    ends. An opt-out that also went quiet would be the disease, not the cure."""
    missing, blocking = grooming_gaps(repo_root, type_, text)
    if not missing:
        return
    if not blocking:
        print(f"warning: this {type_} is ungroomed (no {', '.join(missing)}) - written anyway, "
              f"because this project records `sprint.breakdown: judgement`. `sprint plan` will "
              f"quote it at a flat floor, not an estimate.", file=sys.stderr)
        return
    raise ValueError(
        f"{type_} is UNGROOMED - refused. Nothing was allocated, nothing was written.\n"
        f"  Missing: {', '.join(missing)}\n"
        f"  Why: `sprint plan` REFUSES a batch holding this unit, so filing it this way mints "
        f"work nobody can plan. Without `Affects` the planner cannot size it (the complexity "
        f"seed is 0, so its forecast collapses to a flat floor nobody labelled as a fallback) "
        f"and cannot see that two units touch the SAME FILE - it would report them as safely "
        f"parallel when they will collide. Without a size, the estimate is a guess wearing a "
        f"number.\n"
        f"  Supply:\n"
        + "".join(f"    {_GROOM_FLAG.get(m, m)}\n" for m in missing) +
        f"  e.g. --affects \"scripts/sprint.py, scripts/file_finding.py\" --points 5\n"
        f"  You know which files this touches NOW. Nobody knows it better at plan time - and "
        f"an `Affects` the parser cannot read as a path (a prose phrase, a bare word) counts "
        f"as no `Affects` at all.\n"
        f"  Opt out ONLY as a recorded decision: set `sprint.breakdown: judgement` in "
        f"sdlc-studio/.config.yaml and this becomes a warning, at both ends.")


# --- The one resolvable-Affects predicate (every writer's single seam) -----------------------
#
# A declared `Affects` naming only paths with nothing behind them is a fictional footprint: the
# plan's collision analysis mis-groups the unit, the engagement floor under-reads it, and gate's
# changed-surface pass reads it too - all while the command exits 0. `file_finding.file` refused
# it already (through the grooming gate); `artifact new` and `refine apply` did not, so five of
# 23 stories minted through one decomposition run carried a wrong `Affects`.
#
# This is the ONE seam the three writers and the grooming gate all resolve `Affects` through, so
# a path one command mints is never one another refuses, and a fourth writer added later cannot
# quietly resolve paths by its own means. `sprint.breakdown` reads `unresolvable_affects` too, so
# the mint check and the plan gate cannot drift on what 'resolvable' means.
#
# It refuses ONLY when a path is declared AND none of the declared paths resolves. A path to a
# file the unit will CREATE cannot resolve yet and is the ordinary case, so SOME unresolved paths
# are legitimate; ALL of them is the error - exactly the rule the grooming gate already applies.
#: Directory names never worth walking for a basename match (VCS internals, caches, worktree
#: clones of the tree itself). Pruned so the suggestion lookup stays fast and free of noise.
_SUGGEST_SKIP_DIRS = frozenset({".git", "node_modules", "__pycache__", ".mypy_cache",
                                ".pytest_cache", ".local", ".venv", "venv", ".tox", "worktrees"})

#: The types whose declared `Affects` is a sprint footprint the planner reads - a delivery unit
#: (story/bug) or a request (cr). An RFC is excluded for the same reason the grooming gate excludes
#: it: its `Affects` names the files that are the OUTPUT of the decision it settles, so they cannot
#: resolve yet and refusing on them would be theatre. An epic or PRD carries no unit footprint here.
_AFFECTS_CHECKED_TYPES = ("bug", "cr", "story")


def declared_affects(value: str) -> list[str]:
    """The file paths a raw `Affects` value declares, read by the ONE parser the planner uses
    (`sdlc_md.affects_files`), so a value the planner cannot read as a path list (a bare word,
    a prose phrase) yields nothing here too - it is no `Affects` at all, not a fictional one."""
    return sdlc_md.affects_files(f"> **Affects:** {value or ''}")


def unresolvable_affects(repo_root: Path | str, declared: list[str]) -> list[str]:
    """The declared `Affects` paths with nothing behind them on disk - the single resolver seam.

    Every writer (`file_finding.file`, `artifact new`/`batch`, `refine apply`) and the grooming
    gate (`sprint.breakdown`) bottom out HERE, so 'resolvable' has exactly one definition. A path
    resolves against the repo root OR the installed skill dir (`sdlc_md.resolve_affects`)."""
    root = Path(repo_root)
    return [p for p in declared
            if not _is_transient_path(p) and sdlc_md.resolve_affects(root, p) is None]


#: Directories whose contents are CONSUMED by a normal workflow step, so a path under one is
#: expected to stop existing. `changelog.d/` is the case: the repo asks every behaviour change to
#: ship a `changelog.d/<UNIT-ID>.md` fragment and units that comply declare it under `Affects` -
#: then `changelog compose` unlinks the fragment at the release cut. Every complying unit
#: therefore minted an unresolvable-affects warning at exactly the moment it was most correct,
#: and the warning was loudest for the units that followed the rule.
#:
#: Keyed on the DIRECTORY, not on an `<ID>.md` name shape: what makes a fragment transient is
#: where it sits, not what it is called, and a name-shaped rule would exempt a real source file
#: that happened to be named after a unit.
_TRANSIENT_AFFECTS_DIRS = ("changelog.d/",)


def _is_transient_path(path: str) -> bool:
    """True for a declared path whose absence is the workflow working, not a fictional file."""
    p = str(path or "").lstrip("./")
    return any(p.startswith(d) for d in _TRANSIENT_AFFECTS_DIRS)


#: Basenames so common that finding one elsewhere says nothing about whether a declared path is
#: a typo. Every Python package has `__init__.py`; every directory of tests has `conftest.py`.
#: The typo inference needs a DISTINCTIVE name to work at all, so these opt out of it rather
#: than produce a refusal whose suggestion list is dozens of unrelated files.
_AMBIGUOUS_BASENAMES = frozenset({
    "__init__.py", "conftest.py", "setup.py", "__main__.py",
    "README.md", "index.md", "_index.md", "CHANGELOG.md", "AGENTS.md", "CLAUDE.md",
    "package.json", "tsconfig.json", "Makefile", "Dockerfile", ".gitignore",
})


def basename_matches(repo_root: Path | str, path: str) -> list[str]:
    """Real files in the repo carrying the basename of an unresolvable `path`, as repo-relative
    paths (sorted). The lookup behind the refusal's suggestion; empty when nothing carries the
    basename. A wrong directory prefix is the measured hazard - the same wrong prefix was typed
    six times in one session - so the basename is almost always right and the tool holds the
    answer at the moment it refuses."""
    import os  # noqa: PLC0415 - local: only the refusal path walks the tree
    root = Path(repo_root)
    base = os.path.basename(str(path).rstrip("/"))
    if not base:
        return []
    # A COMMON basename carries no information about whether this is a typo. The whole
    # inference is "the basename exists elsewhere, so the file is there and the directory is
    # wrong" - which holds for a distinctive name and collapses for `__init__.py`, `README.md`
    # or `conftest.py`, where a match says only that Python projects have those everywhere. A
    # unit genuinely CREATING one was refused as a typo, and the suggested paths were dozens of
    # unrelated files. Returning no suggestion lets the creation through, which is the correct
    # side to fail on: the cost of a wrong refusal is a blocked author, and the cost of a missed
    # suggestion is one the resolvable-affects check catches anyway.
    if base in _AMBIGUOUS_BASENAMES:
        return []
    out: list[str] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in _SUGGEST_SKIP_DIRS]
        if base in filenames:
            out.append(os.path.relpath(os.path.join(dirpath, base), root))
    return sorted(out)


def fictional_affects(repo_root: Path | str, declared: list[str]) -> list[str]:
    """The declared paths that are a TYPO, as opposed to a file the unit will CREATE.

    THE ONE PREDICATE behind every refusal of a declared-but-unresolvable `Affects` - the writer
    check here and the grooming gate in `sprint.breakdown` both bottom out on it, which is what
    `test_the_predicate_and_the_grooming_gate_never_disagree` pins.

    A path that does not resolve is not evidence of a mistake. In a project that has just been
    created, EVERY path a story declares is unresolvable, because the story describes code nobody
    has written yet - and refusing that refuses the first sprint plan of every new project.
    What the rule was written for is the measured hazard: a wrong directory prefix on a file that
    really exists, typed six times in one session.

    The two are already distinguishable by the lookup the refusal's own suggestion uses. A
    basename that exists elsewhere in the tree is a typo - the file is there and the path is
    wrong. A basename that exists nowhere is a file the unit will create. So the decision and the
    message it prints come from ONE computation rather than from a rule restated beside its own
    explanation (LL0042), and no second heuristic is introduced for a question already answered.
    """
    root = Path(repo_root)
    return [p for p in unresolvable_affects(root, declared) if basename_matches(root, p)]


def affects_suggestions(repo_root: Path | str, unresolvable: list[str]) -> str:
    """The 'did you mean' lines for a refusal, one per unresolvable path. A UNIQUE basename match
    is named as the likely correction; SEVERAL are listed with a note that the tool cannot choose
    between them; NONE says so plainly, so the author is never sent to a file the tool invented.

    Built where the predicate lives so every writer's refusal carries the same suggestion. Help,
    never a correction: nothing is rewritten on the author's behalf, and a guess is never an
    answer."""
    import os  # noqa: PLC0415 - local, as `basename_matches`
    lines: list[str] = []
    for p in unresolvable:
        matches = basename_matches(repo_root, p)
        base = os.path.basename(str(p).rstrip("/"))
        if len(matches) == 1:
            lines.append(f"    {p}: did you mean {matches[0]}?")
        elif len(matches) > 1:
            lines.append(f"    {p}: {base} exists at {', '.join(matches)} - cannot choose "
                         f"between them, name the one you meant")
        else:
            lines.append(f"    {p}: no file named {base} found in the repo")
    return "\n".join(lines)


#: The severities the release bar counts open, as every bar since v6.5 does.
_BAR_COUNTS = ("critical", "high", "medium")
#: Programs that only read or print text, so words that name the bar are text to them.
_TEXT_ONLY = frozenset("grep egrep fgrep rg ag ack git echo printf cat head tail sed awk".split())
#: Shells whose quoted argument is a line of its own.
_SHELLS = frozenset("sh bash dash zsh ksh eval".split())
_SETTING = re.compile(r"[A-Za-z_]\w*=")

#: Verify verbs that run something other than the line itself.
_OTHER_VERBS = ("pytest", "jest", "vitest", "go", "file", "grep", "http", "manual", "manually")


def _runs_the_bar(line: str) -> bool:
    """Whether `line` cannot exit 0 while the release bar is red: after its last `;` it is
    commands joined by `&&` alone, and one of them names `known_issues.py` and then `bar`. Its
    program may be anything but one that only reads or prints text. A line with any other
    operator, a `!`, or `--at` or `--root` (another tree) is let by, and so is one that cannot
    be read: refusing a line that could pass is worse than missing one that cannot."""
    lexer = shlex.shlex(line.replace("<skill>", "skill"), posix=True, punctuation_chars=True)
    lexer.whitespace_split, lexer.commenters = True, ""
    try:
        tokens = list(lexer)
    except ValueError:
        return False
    commands: list[list[str]] = [[]]
    ended = commands
    target = False
    for token in tokens:
        if token.startswith("#"):
            break
        if target:
            target = False
        elif set(token) <= set("<>&") and set(token) & set("<>"):
            target = True
        elif token == ";":
            ended, commands = commands, [[]]
        elif token == "&&":
            commands.append([])
        elif set(token) <= set("();<>|&") or token in ("!", "{", "}"):
            return False
        else:
            commands[-1].append(token)
    if commands == [[]]:                # the line ends with its `;`
        commands = ended
    return any(_names_the_bar(words) for words in commands)


def _names_the_bar(words: list[str]) -> bool:
    """Whether one command runs `known_issues.py bar` on this tree."""
    while words and _SETTING.match(words[0]):
        words = words[1:]
    program = os.path.basename(words[0]) if words else ""
    if program in _TEXT_ONLY or any(w.startswith(("--at", "--root")) for w in words):
        return False
    if program in _SHELLS and (nested := [w for w in words if " " in w]):
        return _runs_the_bar(nested[0])
    return any(os.path.basename(word) in ("known_issues.py", "known_issues")
               and "bar" in words[at + 1:] for at, word in enumerate(words))


def bar_self_reference(severity: str, verifiers: list[str]) -> str | None:
    """Why a bug can never pass its own criterion: it is at a severity the release bar counts and
    a verifier runs that bar, which fails while the bug is open. None otherwise."""
    if str(severity or "").strip().lower() not in _BAR_COUNTS:
        return None
    for expr in verifiers:
        line = str(expr).strip().strip("`")
        head, _, tail = line.partition(" ")
        if head.lower() in _OTHER_VERBS:
            continue
        if _runs_the_bar(tail if head.lower() == "shell" else line):
            return (f"`Verify: {expr}` runs the release bar, which fails while a {severity} bug "
                    f"is open, this one included, so it can never pass: name a check of the fix "
                    f"itself")
    return None


def _verify_selectors(fields: dict) -> list[str]:
    """Every `Verify:` expression this artefact's criteria carry, from the fields a writer holds.

    TWO SHAPES, because the two writers hold them differently and the guard must see both. The
    finding filer carries criteria as PROSE with the `**Verify:**` marker inline; `artifact.py new`
    carries `--verify` as a LIST of BARE selectors, positionally paired with `--ac`, and only
    renders the marker later. Reading the marker alone is why the guard fired on one creation path
    and not the other, while US0667's criterion claimed both - a reader that sees one writer's
    shape is a guard with a side door.
    """
    import re as _re  # noqa: PLC0415 - local: only the write path parses these
    out: list[str] = []
    for value in (fields.get("acs") or []):
        for m in _re.finditer(r"\*\*Verify:\*\*\s*(.+)", str(value)):
            out.append(m.group(1).strip())
    for key in ("verify", "acs_text", "body"):
        val = fields.get(key)
        # A list under `verify` is the bare-selector shape: each item IS the expression, with no
        # marker to match. Anything else is prose that must carry the marker to count.
        if isinstance(val, (list, tuple)):
            out.extend(str(v).strip() for v in val)
            continue
        for m in _re.finditer(r"\*\*Verify:\*\*\s*(.+)", str(val or "")):
            out.append(m.group(1).strip())
    return [s for s in out if s]


def _classify_selector(verify_ac, root: Path, expr: str) -> tuple[bool, str]:
    """`(is_a_typo, detail)` for a selector `selector_resolves` answered False for.

    That predicate answers False for four distinct facts and the guard may only refuse the two
    that are mistakes an author fixes by reading a file:

      the file listed its nodes, this node is not among them  -> TYPO only when the node is a
          NEAR MISS of one that exists: the method exists under another class (the recurring
          shape: real file, real method, wrong class), or a method of the named class is a
          close match. Refuse, naming it. Otherwise NOT YET WRITTEN. Accept: a bug is filed
          before its fix, so its test does not exist yet, and the flag exists for that ordering.
          The first `verify_ac run` reports the criterion RED, which is the net.
      the file does not exist, but its basename exists elsewhere -> a mistyped PATH. Refuse, and
          NAME THE PATH, which is the whole value of having looked. The same two-way split
          `fictional_affects` draws for a declared path.
      the file does not exist and no file of that name does    -> ORDERING. Accept. Writing the
          story before the test, and every story in a greenfield project.
      the file EXISTS but yields no node list                  -> ENVIRONMENT. Accept. A missing
          import, a syntax error, dependencies not installed. Refusing this would tell an author
          their test does not exist while it sits on disk, in every fresh clone.

    `detail` is the near miss on a refusal and the reason on an acceptance; either may be empty.
    """
    import os  # noqa: PLC0415 - local: matches `basename_matches`, which is the only other
    #                             reader here and imports it the same way. Taking it from module
    #                             scope raised NameError, which the fail-closed `except` below
    #                             swallowed into a silent refusal with no hint - the exact reason
    #                             that handler now records what it caught instead of discarding it.
    try:
        target = verify_ac.selector_target_file(expr, cwd=root)
        if target is None:
            # Defensive, and unreachable through `selector_resolves` today: that function answers
            # None - not False - when the same parser finds no target, so such a selector is
            # already classed unjudged before it reaches here. Kept because the alternative is to
            # let `(root / None)` raise and be caught below, which makes the verdict depend on an
            # exception rather than on a decision.
            return (True, "")
        if verify_ac.selector_collected(expr, cwd=root):
            # Nodes were listed and this one is absent. The licence to accept covers the NODE
            # case only: a `-k` pattern that selects nothing, or a bare file that collects
            # nothing, is refused exactly as before - a pattern names no test to write later.
            node_target, _file = verify_ac._selector_target(expr, cwd=root)
            if not node_target or "::" not in node_target:
                return (True, "")
            # A TYPO only when the guard can name what the author meant; the near-miss reader
            # is scoped to the named class, so a class the file does not collect - the
            # not-yet-written test - has no candidates and files.
            hint = verify_ac.selector_near_miss(expr, cwd=root)
            if hint and _extends_a_sibling(verify_ac, root, node_target, _file):
                return (False, "")
            return (True, hint) if hint else (False, "")
        if (root / target).exists():
            return (False, f"{target} exists but will not collect here")
        matches = basename_matches(root, target)
        if matches:
            base = os.path.basename(str(target))
            if len(matches) == 1:
                return (True, f"no file at {target}; did you mean {matches[0]}")
            return (True, f"no file at {target}; {base} exists at {', '.join(matches)} - "
                          f"name the one you meant")
        # SILENT. Writing the story before the test is the NORMAL ordering, and in a greenfield
        # project it is the only ordering available - so a note here fires on every story anyone
        # writes. A warning that fires on the normal case is one an author learns to scroll past,
        # which costs the signal in the case that matters. The environment case above is not
        # normal and does keep its note.
        return (False, "")
    except Exception as exc:  # noqa: BLE001 - fail CLOSED: unclassifiable keeps the refusal
        # RECORDED, never discarded. A blanket catch here silently converted a defect in this
        # function into "refuse with no explanation", which reads to an author exactly like a
        # correct refusal - and hid a NameError through a whole test run.
        sdlc_md.debug("file_finding.classify_selector", exc)
        return (True, "")


def _extends_a_sibling(verify_ac, root: Path, node_target: str, test_file: str) -> bool:
    """Whether a node the file does not collect is a NEW test named by extending a method of
    the same class (`test_x` collected, `test_x_in_slug_form` named), and so not a typo. A name
    collected anywhere in the file is never new, so the wrong-class near miss is still refused,
    and a one-letter slip extends nothing."""
    head, _, leaf = node_target.rpartition("::")
    nodes = verify_ac._collect_nodes(test_file, root) or []  # noqa: SLF001 - the one collector
    if any(n.rpartition("::")[2] == leaf for n in nodes):
        return False
    siblings = [n.rpartition("::")[2] for n in nodes if n.rpartition("::")[0] == head]
    extended = [s for s in siblings if leaf.startswith(f"{s}_")]
    # A near miss of any sibling it does NOT extend is still a typo, whatever else it extends:
    # `test_names_a_retried_seat` extends `test_names` and misspells `test_names_a_retired_seat`.
    # The cutoff is the one `verify_ac.selector_near_miss` refuses at.
    import difflib  # noqa: PLC0415 - local: only reached on a refusal path
    others = [s for s in siblings if s not in extended]
    return bool(extended) and not difflib.get_close_matches(leaf, others, n=1, cutoff=0.6)


def check_verify_selectors(repo_root: Path | str, fields: dict) -> list[tuple[str, str]]:
    """Refuse - BEFORE an id is allocated or a byte written - a `Verify:` selector naming a test
    that does not exist. Returns `(selector, why)` for each one it could not JUDGE, so the caller
    reports the reason that actually applies rather than a fixed list of three that may all be
    false for the selector in hand.

    `verify_ac.selector_resolves` already answers this and `unresolvable_stamps` already reports
    it; no writer called either, so an AC could be authored, committed and read as evidence while
    pointing at nothing. The error surfaced only when somebody later ran `verify_ac`, and only if
    they did. This repository's own scar: four units shipped with Verify lines verifying NOTHING,
    and it recurred twice in one session - the author typed the class name the test OUGHT to have
    had rather than reading the file, both times a single `awk` away.

    THE ONE READER. `selector_resolves` decides, never a second copy: a divergent reader is the
    defect this repository has now filed four times, and it would be especially pointless here
    where the first implementation is complete and tested.

    UNJUDGEABLE IS NOT UNRESOLVABLE. An unknown runner, a `shell` verifier, a runner not installed
    on this machine - all return None and are ACCEPTED, then reported. Refusing what cannot be
    judged would make every writer unusable on a machine missing one runner, which is a worse
    failure than the one being fixed.
    """
    selectors = _verify_selectors(fields)
    if not selectors:
        return []
    import verify_ac  # noqa: PLC0415 - local: the ONE resolver, shared with the sweep
    root = Path(repo_root)
    dead, unjudged = [], []
    stamp = f"# x\n\n> **Provenance:** {prose_value(fields, 'provenance')}\n"
    for expr in selectors:
        if verify_ac.refusal(stamp, expr, root):
            unjudged.append((expr, "outside text, whose line is not looked up"))
            continue
        try:
            verdict = verify_ac.selector_resolves(expr, cwd=root)
        except Exception:  # noqa: BLE001 - a resolver fault must not become a refusal
            verdict = None
        if verdict is False:
            # REFUSE A TYPO, NEVER AN ORDERING. `selector_resolves` answers False for four
            # different facts and only two are mistakes the author can fix by reading a file.
            is_typo, detail = _classify_selector(verify_ac, root, expr)
            (dead if is_typo else unjudged).append((expr, detail))
        elif verdict is None:
            unjudged.append((expr, "unknown runner, shell verifier, or a runner not installed"))
    if dead:
        # Name the NEAR MISS where there is one. A refusal saying only "this does not resolve"
        # sends the author back to grep - the step they skipped to get here. The classifier has
        # already found the near path where the FILE was mistyped; the node-level hint is asked
        # for only when it has not, so the reader is never given two answers to one question.
        lines = []
        for e, detail in dead:
            hint = detail
            if not hint:
                try:
                    hint = verify_ac.selector_near_miss(e, cwd=root)
                except Exception:  # noqa: BLE001 - a hint must never displace the refusal
                    hint = None
            lines.append(f"    {e}" + (f"\n      -> {hint}" if hint else ""))
        raise ValueError(
            "a `Verify:` selector names no test that exists - refused. Nothing was allocated, "
            "nothing was written.\n"
            + "\n".join(lines)
            + "\n  Why: the Verify line is the only mechanical part of an acceptance criterion, "
              "so a selector resolving to nothing turns a checkable claim into prose while "
              "keeping the appearance of a check - and the failure is silent and time-shifted, "
              "surfacing only if somebody later runs `verify_ac`.\n"
              "  The overwhelmingly common cause is a real test named slightly wrong: read the "
              "file rather than typing the name it ought to have had."
        )
    return unjudged


def check_affects_resolvable(repo_root: Path | str, affects_value: str,
                             type_: str | None = None, label: str = "") -> None:
    """Refuse - BEFORE an id is allocated or a byte written - a declared `Affects` that resolves
    to nothing. The check EVERY writer runs (`file_finding.file`, `artifact new`/`batch`,
    `refine apply`), from the same seam the grooming gate reads, so a path one command mints
    another never refuses and a future writer added without it fails US0323's routing check.

    Refuses only when a path is declared, none resolves, AND at least one of them is a TYPO by
    `fictional_affects` - a basename that exists elsewhere in the tree. An absent `Affects`, one
    with at least one resolving path (the file the unit will CREATE alongside an existing one),
    and one naming only files that exist nowhere at all (a greenfield unit, BG0558) are untouched
    - the ordinary case is unaffected. `type_`, when given, scopes the check to a unit
    whose `Affects` is a sprint footprint (`_AFFECTS_CHECKED_TYPES`): an RFC's declared files are
    the output of its decision, so it is skipped exactly as the grooming gate skips it. Honours
    the recorded grooming opt-out (`sprint.breakdown: judgement`): a warning, not a refusal, so
    this is never the one gate an opted-out project cannot escape. `label` names the unit in a
    batch refusal (a story of a decomposition), so the message says WHICH one carried the bad
    path."""
    if type_ is not None and type_ not in _AFFECTS_CHECKED_TYPES:
        return
    declared = declared_affects(affects_value)
    if not declared:
        return
    unresolvable = unresolvable_affects(repo_root, declared)
    if len(unresolvable) != len(declared):
        return  # at least one path resolves - a file the unit will CREATE is legitimate
    if not fictional_affects(repo_root, declared):
        return  # nothing carries these basenames anywhere: the unit CREATES them all
    where = f"{label}: " if label else ""
    suggestions = affects_suggestions(repo_root, unresolvable)
    import sprint  # noqa: PLC0415 - local: the writer reads the planner's opt-out, not its weight
    if sprint.breakdown_mode(repo_root) == "judgement":
        print(f"warning: {where}the declared Affects resolves to nothing "
              f"({', '.join(unresolvable)}) - written anyway, because this project records "
              f"`sprint.breakdown: judgement`.\n{suggestions}", file=sys.stderr)
        return
    raise ValueError(
        f"{where}the declared Affects resolves to nothing - refused. Nothing was allocated, "
        f"nothing was written.\n"
        f"  No declared path exists on disk: {', '.join(unresolvable)}\n"
        f"{suggestions}\n"
        f"  Why: a fictional footprint mis-groups the unit in the plan's collision analysis, "
        f"under-reads it in the engagement floor, and misreports it in gate's changed-surface "
        f"pass - all while the command exits 0. A path to a file the unit will CREATE is fine, "
        f"and so is a whole `Affects` of them - the check refuses only when no declared path "
        f"resolves AND one of them carries a filename that already exists elsewhere, which is "
        f"a mistyped directory rather than a file you have not written yet.\n"
        f"  Fix the directory prefix (the basename is usually right), or drop the wrong path. "
        f"Opt out ONLY as a recorded decision: `sprint.breakdown: judgement` in "
        f"sdlc-studio/.config.yaml makes this a warning.")


# --- The understated footprint: a source file declared without its existing test ------------
#
# A declared `Affects` is where the FIX LANDS, not where the evidence was READ. A filer who names
# only the file the defect was observed in declares a footprint smaller than the change, and this
# repository's own doctrine says a fix arrives with a test - so a unit touching a source file whose
# test already exists will touch that test too. Nothing refused an understated `Affects`, so it
# caused silently exactly the three harms a FICTIONAL one is refused for: the plan's collision
# analysis mis-groups the unit, the engagement floor under-reads it, and gate's changed-surface
# pass misreports it - all while the filing exits 0. One audit filed 54 artefacts this way and not
# one named a test file.
#
# The check NAMES the path rather than inventing one: it fires only where the companion test
# EXISTS on disk, so the author is never sent to a file the tool made up. A warning, not a
# refusal - the finding in hand is worth more than a perfect footprint, and a refusal here would
# lose it. What must not happen is silence.

#: Directories a test lives in relative to its source, by the conventions the suites in this family
#: use, most conventional first. `""` is the source's own directory (`foo.py` / `test_foo.py`);
#: `../tests` is the package-sibling suite (`scripts/lib/sdlc_md.py` is tested by
#: `scripts/tests/test_sdlc_md.py`), which the source's own subtree never reaches.
_TEST_DIRS = ("tests", "", "test", "__tests__", "spec", "../tests", "../test", "../__tests__")

#: (source suffix, companion basename template) - the test-naming conventions worth deriving. A
#: language absent from this table simply yields no candidate, which is silence, not a wrong guess.
_TEST_NAMES = {
    ".py": ("test_{stem}.py",),
    ".go": ("{stem}_test.go",),
    ".js": ("{stem}.test.js", "{stem}.spec.js"),
    ".jsx": ("{stem}.test.jsx", "{stem}.spec.jsx"),
    ".ts": ("{stem}.test.ts", "{stem}.spec.ts"),
    ".tsx": ("{stem}.test.tsx", "{stem}.spec.tsx"),
    ".mjs": ("{stem}.test.mjs", "{stem}.spec.mjs"),
}


def is_test_path(path: str) -> bool:
    """Test-shaped by the conventions this family's suites use: `test_x.py`, `x_test.go`,
    `x.test.ts`, `x.spec.ts`."""
    stem = PurePosixPath(str(path).replace("\\", "/")).stem
    return (stem.startswith("test_") or stem.endswith("_test")
            or stem.endswith(".test") or stem.endswith(".spec"))


def companion_test_candidates(path: str) -> list[str]:
    """The paths a test for `path` would sit at by convention, most conventional first. Empty for
    a test file, a file with no extension this family tests, or a path that is not a file."""
    p = PurePosixPath(str(path).replace("\\", "/").rstrip("/"))
    if not p.name or is_test_path(p.name):
        return []
    names = _TEST_NAMES.get(p.suffix)
    if not names:
        return []
    import posixpath  # noqa: PLC0415 - local: only this derivation normalises a `..` segment
    out: list[str] = []
    for d in _TEST_DIRS:
        base = posixpath.normpath(str(p.parent / d)) if d else str(p.parent)
        if base.startswith(".."):
            continue  # a source at the repo root has no parent-sibling suite
        for name in names:
            cand = posixpath.normpath(posixpath.join(base, name.format(stem=p.stem)))
            if cand not in out:
                out.append(cand)
    return out


def missing_companion_tests(repo_root: Path | str, affects_value: str,
                            type_: str | None = None) -> list[tuple[str, str]]:
    """`(source, companion_test)` for each declared source file whose test EXISTS on disk and which
    the declared `Affects` does not name. Read-only; the single seam behind the filing warning.

    Empty when the footprint already names a test file for a source (the fix is declared), when no
    companion exists (nothing to name), or for a type whose `Affects` is not a sprint footprint -
    an RFC's declared files are the OUTPUT of its decision, exactly as the resolvable check
    skips it."""
    if type_ is not None and type_ not in _AFFECTS_CHECKED_TYPES:
        return []
    declared = declared_affects(affects_value)
    if not declared:
        return []
    import posixpath  # noqa: PLC0415 - local: comparing two spellings of one path
    # normpath, never lstrip("./"): lstrip takes a SET of characters, so it would eat the leading
    # dot of a dot-directory (`.claude/...` -> `claude/...`) as readily as a `./` prefix.
    have = {posixpath.normpath(str(p).replace("\\", "/")) for p in declared}
    root = Path(repo_root)
    out: list[tuple[str, str]] = []
    for src in declared:
        if is_test_path(src):
            continue
        for cand in companion_test_candidates(src):
            if cand in have:
                break  # the footprint already declares a test beside this source
            if sdlc_md.resolve_affects(root, cand) is not None:
                out.append((src, cand))
                break
    return out


def complete_affects(repo_root: Path | str, affects_value: str,
                     type_: str | None = None) -> tuple[str, list[tuple[str, str]]]:
    """The declared `Affects` with each source file's EXISTING companion test folded in, plus the
    `(source, test)` pairs that were added. Read-only over the tree; nothing is invented, because
    `missing_companion_tests` fires only where the test is already on disk.

    Warning about the gap was not enough. The message printed, the artefact was written with the
    understated footprint anyway, and the plan then read it - so the harm the warning described
    happened every time it was shown. The tool holds the exact path at the moment it complains, so
    it writes it: a fix lands in the source AND its test, and a footprint naming one is short by
    the other."""
    missing = missing_companion_tests(repo_root, affects_value, type_)
    if not missing:
        return str(affects_value or ""), []
    written = str(affects_value or "").strip().rstrip(",").rstrip()
    return ", ".join([written, *(t for _s, t in missing)]), missing


def report_completed_affects(added: list[tuple[str, str]], label: str = "") -> None:
    """Say what was added to the footprint and why. Not silent: an author who did not mean the
    fix to touch the test must be able to see the tool widened their declaration and edit it."""
    if not added:
        return
    where = f"{label}: " if label else ""
    lines = "\n".join(f"    {src} is tested by {cand} - added to Affects"
                      for src, cand in added)
    print(f"note: {where}the declared Affects named source files without their existing tests, so "
          f"the footprint was understated - a fix lands in both.\n{lines}\n"
          f"  Why it matters: an understated footprint mis-groups the unit in the plan's "
          f"collision analysis, under-reads it in the engagement floor and misreports it in "
          f"gate's changed-surface pass.\n"
          f"  Affects is where the FIX LANDS, not where the evidence was read. Edit the artefact "
          f"if the fix genuinely will not touch the test.", file=sys.stderr)


def warn_missing_companion_tests(repo_root: Path | str, affects_value: str,
                                 type_: str | None = None, label: str = "") -> list[tuple[str, str]]:
    """Report an understated footprint without changing it, and return the pairs reported. Kept as
    the read-only half for callers that inspect a footprint they do not own (`complete_affects` is
    what the FILER uses, because a filer can fix what it finds)."""
    missing = missing_companion_tests(repo_root, affects_value, type_)
    if not missing:
        return []
    where = f"{label}: " if label else ""
    lines = "\n".join(f"    {src} has a test at {cand}, which Affects does not name"
                      for src, cand in missing)
    print(f"warning: {where}the declared Affects names source files without their existing "
          f"tests - a fix lands in both, so the footprint is understated.\n{lines}\n"
          f"  Affects is where the FIX LANDS, not where the evidence was read. Add the test "
          f"path(s) above if the fix will touch them.", file=sys.stderr)
    return missing


# --- The derived acceptance criterion: a filed finding carries its own contract -------------
#
# A filed bug carried Steps to Reproduce and a Proposed Fix and NOTHING a lane could deliver
# against. Two costs, both measured on this repository's own backlog: whoever picked the unit up
# had to infer the contract from a summary, and the engagement floor read the unit as unplanned
# and refused the batch that held it.
#
# So a criterion is DERIVED from the finding's own evidence at filing time, when the author's
# context is at its richest. Derived, never invented: the criterion quotes the words the author
# wrote, and where the evidence cannot support one that is STATED in the artefact rather than
# scaffolded. A `{{placeholder}}` reads like content to everything downstream, and a checkbox
# nobody derived is worse still - it would satisfy the engagement floor on a finding that planned
# nothing, which is the exact failure this exists to end. The thin note is therefore a PARAGRAPH:
# `sdlc_md.count_acs` counts checkboxes and AC headings, so a stated absence stays an absence.

#: How many words of a field it takes to state what 'fixed' would look like. Below this the field
#: is a token ('r', 'f', 'see above'), which yields a criterion that only restates the token.
MIN_EVIDENCE_WORDS = 5

#: The opening of the stated-absence paragraph. Exported so the caller (and the test that pins
#: this) matches the tool's own string rather than a second copy of it.
THIN_EVIDENCE_MARK = "No acceptance criterion could be derived from this finding's evidence"

#: Required fields that CLASSIFY a finding (a severity, a priority) or that ARE criteria already.
#: Everything else in a type's `required` tuple is prose evidence, so a required field added later
#: becomes a criterion source without anybody remembering to list it here - the set is derived from
#: `TYPES`, never enumerated beside it.
_NON_EVIDENCE_FIELDS = frozenset({"severity", "priority", "ctype", "acs", "options"})

#: How each evidence field reads as a criterion. A field with no form here still yields one through
#: `_CRITERION_FALLBACK`, so a source this table forgets is covered rather than silently exempt.
_CRITERION_FORM = {
    "steps": "Following the recorded steps no longer reproduces the defect: {gist}",
    "fix": "The proposed fix lands, pinned by a test: {gist}",
    "summary": "The behaviour described is corrected: {gist}",
    "impact": "The impact described no longer follows: {gist}",
}
_CRITERION_FALLBACK = "The recorded {field} is satisfied: {gist}"
_GIST_MAX = 160


def _derived_patterns() -> tuple[re.Pattern, ...]:
    """A matcher for every criterion form this module writes, DERIVED from the forms themselves
    so a form added to `_CRITERION_FORM` is recognised from the moment it is added.

    Whole-form patterns, not prefixes. A prefix is what the first draft used, and
    `_CRITERION_FALLBACK` ("The recorded {field} is satisfied: {gist}") degenerates to the
    two-word prefix "The recorded" - which would have classified an authored criterion opening
    "The recorded impact no longer follows" as tool-derived. A form whose placeholder comes
    first degenerates to nothing at all, and would have matched everything or nothing depending
    on which way the empty string was handled."""
    pats = []
    for form in (*_CRITERION_FORM.values(), _CRITERION_FALLBACK):
        pats.append(re.compile("^" + "".join(
            ".+?" if part.startswith("{") else re.escape(part)
            for part in re.split(r"(\{[^}]*\})", form) if part)))
    return tuple(pats)


#: The `ACn` label `criteria_block` writes ahead of the criterion text, in every spelling this
#: repository emits: `AC1`, `**AC2**` (emphasis already stripped by the caller), `AC3:` and the
#: `### AC4:` heading form. Anchored, and it consumes the separator, so `AC1 The behaviour...`
#: and `AC1: The behaviour...` both reduce to the sentence the derived patterns match. It does
#: NOT match a bare `AC` or a word merely starting with those letters - `ACCEPTED: ...` must
#: survive intact, or stripping the number would start eating authored prose.
_AC_NUMBER_RE = re.compile(r"^AC\d+[a-z]?\s*:?\s*", re.IGNORECASE)


def is_derived_criterion(line: str) -> bool:
    """True when a criterion line is one THIS MODULE wrote from a finding's prose, rather than
    one an author wrote.

    A derived criterion restates the finding: "The behaviour described is corrected: <the first
    160 characters of the summary>". It is a placeholder that reads like content - it satisfies
    every "has criteria" check in the repo while being unjudgeable, because nothing in it says
    what passing looks like. Nine bugs reached a plannable batch in that state.

    Matched against the whole form, read from `_CRITERION_FORM` rather than copied, so the
    writer and the detector cannot drift apart.

    THE AC NUMBER IS STRIPPED TOO, and forgetting it made this whole limb inert. This function
    shipped 2026-08-04; the `**ACn**` marker was added to `criteria_block` two days later, and
    nothing re-ran the detector against its own writer. From then until 2026-08-18 the writer
    emitted ONLY the numbered form, so this matched ZERO output of the module it lives in - the
    placeholder that reads like content passed every "has criteria" check in the repository,
    which is the exact state it exists to catch. The heading spelling is stripped as well,
    because `criteria_are_all_derived` deliberately collects `### ACn:` lines, and an enumerated
    list silently exempts whatever it forgot."""
    body = line.lstrip().lstrip("#").lstrip().lstrip("-*").lstrip()
    for mark in ("[ ]", "[x]", "[X]"):
        if body.startswith(mark):
            body = body[len(mark):].lstrip()
            break
    body = body.replace("**", "").strip()
    body = _AC_NUMBER_RE.sub("", body, count=1).lstrip()
    return any(pat.match(body) for pat in _derived_patterns())


def criteria_are_all_derived(text: str) -> bool:
    """True when a unit HAS criteria and every one of them is tool-derived.

    False when it has none at all - that is a different state with a different fix, and the
    caller is expected to ask `validate._has_criteria` for it. Reporting both through one
    boolean is what let the two hide behind each other."""
    _md = sdlc_md
    lines, in_ac = [], False
    for line in text.splitlines():
        if line.startswith("## "):
            in_ac = "acceptance criteria" in line.lower()
            continue
        if not in_ac or not line.strip():
            continue
        if _md.UNGROOMED_AC_TOKEN in line or line.lstrip().startswith(">"):
            continue
        if line.lstrip()[:1] in ("-", "*") or _md.AC_HEADING_RE.match(line):
            lines.append(line)
    return bool(lines) and all(is_derived_criterion(ln) for ln in lines)


def evidence_fields(type_: str) -> tuple[str, ...]:
    """The prose fields of a type a criterion can be derived from, read off the type's OWN
    `required` tuple minus the fields that classify rather than evidence. Derived, so a required
    field added to `TYPES` later is a criterion source from the moment it is added."""
    return tuple(k for k in TYPES.get(type_, {}).get("required", ())
                 if k not in _NON_EVIDENCE_FIELDS)


def evidence_gist(value) -> str:
    """One field's evidence as a single clause: fenced/indented code stripped (an illustration is
    not a statement of the contract), `{{placeholder}}` scaffolding removed, whitespace collapsed,
    cut at the first sentence and bounded. Empty when nothing substantive is left."""
    text = _strip_code_blocks(str(value or ""))
    text = re.sub(r"\{\{.*?\}\}", " ", text)
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.DOTALL)
    flat = " ".join(text.split())
    if not flat:
        return ""
    m = re.search(r"[.!?](?:\s|$)", flat)
    first = flat[:m.start() + 1] if m else flat
    if len(first) > _GIST_MAX:
        first = first[:_GIST_MAX].rsplit(" ", 1)[0].rstrip(" ,;:") + "..."
    return first.strip()


def _is_thin(gist: str) -> bool:
    """A gist too thin to state a contract from: fewer than `MIN_EVIDENCE_WORDS` words."""
    return len(gist.split()) < MIN_EVIDENCE_WORDS


def derived_criteria(type_: str, fields: dict) -> list[str]:
    """The acceptance criteria derived from a finding's own evidence, one per evidence field that
    carries enough to state a contract from. Empty when the author supplied their own `acs` (an
    authored criterion is never displaced by a derived one) and when every field is thin."""
    if fields.get("acs"):
        return []
    out: list[str] = []
    for key in evidence_fields(type_):
        gist = evidence_gist(fields.get(key))
        if not gist or _is_thin(gist):
            continue
        form = _CRITERION_FORM.get(key, _CRITERION_FALLBACK)
        out.append(form.format(field=key, gist=gist))
    return out


def thin_evidence_note(type_: str, fields: dict) -> str:
    """The stated absence written in place of a criterion, naming the fields whose evidence was
    too thin. A paragraph, deliberately: it must read as an absence to a human AND count as one
    to `sdlc_md.count_acs`, or a finding that planned nothing would pass the engagement floor."""
    thin = [k for k in evidence_fields(type_) if _is_thin(evidence_gist(fields.get(k)))]
    named = ", ".join(f"`{k}`" for k in thin) or "none of its prose fields"
    return (f"{THIN_EVIDENCE_MARK}: {named} carries fewer than {MIN_EVIDENCE_WORDS} words of "
            f"substance, so nothing here states what fixed would look like. Whoever picks this "
            f"up agrees the contract with the author before starting - this is a stated gap, "
            f"not a criterion to tick.")


#: The remedy a refusal or a warning for a missing reach or invariant names.
REACH_REFUSAL = ("name every code path and entry point the defect reaches (--reach, repeatable, "
                 "or a `reach` list in the --fields-file document) and the rule its Impact "
                 "states over all of them (--invariant)")


#: The two fields that state a bug's whole defect rather than the example its filer saw: the
#: REACH (every code path and entry point the defect reaches, one per line) and the INVARIANT
#: (the rule the bug's Impact states, worded to hold over every path in the reach). A bug fixed at
#: the one path its filer reproduced leaves the rest of its reach broken, so the invariant is the
#: bug's first criterion and the reach is a section of its own.
REACH_FIELDS: tuple[str, ...] = ("reach", "invariant")
#: The label the invariant criterion carries, inside the bold marker `sdlc_md.AC_BULLET_RE` reads.
INVARIANT_LABEL = "(invariant)"
#: The keys only a bug reads: its reach, its invariant and its origin with that origin's source.
#: No other type's writer records all four (`artifact.py new` wrote a CR's reach and dropped the
#: rest), so a creator refuses them there rather than file the artefact without them
#: while the filer believes they were recorded.
BUG_ONLY_FIELDS: tuple[str, ...] = (*REACH_FIELDS, "origin", "origin_source")


def refuse_bug_only_fields(type_: str, fields: dict) -> None:
    """Raise ValueError naming each bug-only key `fields` holds when `type_` is not a bug.

    A key counts as given when present with any value but None, so an empty `--invariant ""` on a
    CR is refused as a filled one is. `file_finding.py file`, `artifact.py new` and `new_batch` call
    it before each reserves an id."""
    if type_ == "bug":
        return
    given = [k for k in BUG_ONLY_FIELDS if fields.get(k) is not None]
    if given:
        one = len(given) == 1
        raise ValueError(
            f"{', '.join(f'`{k}`' for k in given)}: only a bug records "
            f"{'this field' if one else 'these fields'}, and type `{type_}` would be written "
            f"without {'it' if one else 'them'}, so {'it is' if one else 'they are'} refused "
            f"rather than dropped; file a bug, or drop {'it' if one else 'them'}. "
            "Nothing was written")


def _reach_items(value) -> list[str]:
    """The lines a `reach` value holds, as written: a string, and each item of a list, read one
    line per item, blank ones skipped. A list item is split as a string is, so a value
    holding a line break (a repeated `--reach`, a fields-file list) can never carry a later line
    out of its bullet as a heading or a metadata line. Raises ValueError on any other type, so a
    reach is never coerced into text nobody wrote."""
    if value is None:
        return []
    if isinstance(value, str):
        items = [value]
    elif isinstance(value, (list, tuple)):
        items = list(value)
    else:
        raise ValueError(f"`reach` is {type(value).__name__}, not a path or a list of paths")
    for item in items:
        if not isinstance(item, str):
            raise ValueError(f"`reach` holds a {type(item).__name__}, not a path")
    return [line for item in items for line in item.splitlines() if line.strip()]


def reach_paths(value) -> list[str]:
    """The paths a `reach` value names, one per line of a string or of each list item
    (`_reach_items`). A leading list marker on a line (`- `, `* `) is dropped, blank lines are
    skipped. Raises ValueError on any other type, so a reach is never coerced into text nobody
    wrote."""
    out = []
    for item in _reach_items(value):
        text = re.sub(r"^\s*[-*+]\s+", "", item).strip()
        if text:
            out.append(text)
    return out


#: The half of a bug a real-text test is not judging, so `validate.bug_reach_gaps` reads the
#: other half alone.
_STUB_REACH = "## Reach\n\n- the path under test\n\n"
_STUB_CRITERIA = "## Acceptance Criteria\n\n"
_STUB_INVARIANT = f"- [ ] **AC1 {INVARIANT_LABEL}** the rule under test holds\n"


def real_text(field: str, value: str) -> bool:
    """Whether one `reach` entry or one `invariant` is real text, decided by validate's own rule
    (`validate.bug_reach_gaps`, which reads a value through `_unfilled`): the value is written as
    the filer would write it and the check run on the result, so the writer and validate cannot
    disagree. Not real: a `{{...}}` placeholder, empty text, a bare list marker, or dots and
    punctuation alone."""
    import validate  # noqa: PLC0415 - call time: validate imports this module at load
    if field == "reach":
        doc = reach_section({"reach": [value]}) + _STUB_CRITERIA + _STUB_INVARIANT
    else:
        doc = _STUB_REACH + _STUB_CRITERIA + invariant_row({"invariant": value})
    return not any(rule == f"bug-{field}" for rule, _ in validate.bug_reach_gaps(doc))


def missing_reach(fields: dict) -> list[str]:
    """The reach fields a bug's author left out (absent or None), to be derived. A field that IS
    supplied but is not real text (`real_text`: a placeholder, empty text, a bare list marker,
    punctuation alone) is refused with a ValueError naming the field, never written or derived
    over, so a filer is told before any id is reserved."""
    missing = []
    for key in REACH_FIELDS:
        value = fields.get(key)
        if value is None:
            missing.append(key)
            continue
        items = _reach_items(value) if key == "reach" else [str(value)]
        bad = [i for i in items if not real_text(key, i)] or ([] if items else [str(value)])
        if bad:
            raise ValueError(f"`{key}` {bad[0]!r} is not real text (a placeholder, empty text, a "
                             f"bare list marker or punctuation alone) - {REACH_REFUSAL}")
    return missing


#: The reach and the rule `derive_reach` stands in when even the finding's title is not real text
#: and the writer has no filer to ask: fixed sentences, so the bug is still real text throughout.
DERIVED_REACH_FALLBACK = ("The entry point this bug reports (its finding named no path: confirm "
                          "every path it reaches before the bug is built)")
DERIVED_RULE_FALLBACK = "the behaviour this bug reports"


def unslotted(value) -> str:
    """`value` as one line with every `{{...}}` slot removed: the part of a title a derived reach
    or rule may quote, since a slot left in would be read by validate as unfilled."""
    return " ".join(re.sub(r"\{\{.*?\}\}", " ", str(value or "")).split())


def derive_reach(title: str, fields: dict, strict: bool = False) -> dict:
    """`fields` with any missing reach or invariant derived from the finding itself, for a writer
    with no filer to ask (a library caller: the review carry, the red-run filer, the coverage and
    lesson filers). The reach is the finding's declared `Affects`, else its title; the invariant is
    its `impact`, else the first sentence of its summary, else its title, worded as a rule over
    every path in the reach. Each candidate must pass `real_text` (a title has its `{{...}}`
    slots removed first); when none does, a filing command (`strict`) is refused naming the field,
    and any other writer stands in a fixed real sentence. Supplied values win, and a supplied one
    that is not real text is refused (`missing_reach`)."""
    out = dict(fields)
    missing = missing_reach(out)
    name = unslotted(title)

    def _pick(field: str, candidates: list[str], fallback: str) -> str:
        for c in candidates:
            if c and real_text(field, c):
                return c
        if strict:
            raise ValueError(f"`{field}` cannot be derived: the finding has no real text to "
                             f"derive it from - {REACH_REFUSAL}")
        return fallback

    if "reach" in missing:
        declared = declared_affects(prose_value(out, "affects"))
        out["reach"] = declared or [_pick("reach", [name], DERIVED_REACH_FALLBACK)]
    if "invariant" in missing:
        rule = _pick("invariant", [evidence_gist(out.get("impact")),
                                   evidence_gist(out.get("summary")), name], DERIVED_RULE_FALLBACK)
        out["invariant"] = (f"On every path listed under Reach, the defect this bug reports "
                            f"no longer occurs: {rule}")
    return out


def warn_derived_reach(gaps: list[str], where: str = "") -> None:
    """Warn, on stderr, that a filer left a bug's reach or invariant out (`gaps`, from
    `missing_reach`) and `derive_reach` stood one in from the finding. The warning names each
    derived field and tells the filer to confirm it before the bug is built. The filing commands
    call it after the bug is written, so a refusal is never preceded by it."""
    if gaps:
        print(f"warning: {where}bug missing {', '.join(gaps)}, derived from its Affects and "
              f"summary instead; confirm the derived {' and '.join(gaps)} before the bug is "
              f"built, or {REACH_REFUSAL}", file=sys.stderr)


#: The remedy a refusal for a missing or unknown origin names.
ORIGIN_REFUSAL = ("name where the defect came from: --origin regression|gap|pre-existing with "
                  "--origin-source naming the unit it came from (or, for pre-existing, a rough "
                  "date), or `origin` and `origin_source` keys in the --fields-file document")
#: A critic finding tag and the origin it records: a defect the unit introduced into working
#: code is a regression, a new defect or an uncovered case is a gap, and one already true of the
#: tree before the unit is pre-existing. Read in this order, so the gravest tag present wins.
ORIGIN_BY_TAG: tuple[tuple[str, str], ...] = (
    ("[regression]", "regression"), ("[new]", "gap"), ("[gap]", "gap"),
    ("[pre-existing]", "pre-existing"))
_ORIGIN_VALUE_RE = re.compile(r"^\s*([A-Za-z-]+)\s*(?:\((.*)\))?\s*$", re.S)


def _origins() -> tuple[str, ...]:
    import validate  # noqa: PLC0415 - validate owns the vocabulary its check reads
    return validate.BUG_ORIGINS


def origin_from_tags(*texts) -> str | None:
    """The origin a finding's critic tags record (`ORIGIN_BY_TAG`), the gravest present in any of
    `texts`, or None when none carries a tag."""
    joined = " ".join(str(t or "") for t in texts).lower()
    return next((origin for tag, origin in ORIGIN_BY_TAG if tag in joined), None)


def resolve_origin(fields: dict, title: str = "") -> dict:
    """`fields` with its origin written as one `origin` value, `<origin> (<source>)`, and any
    `origin_source` folded into it. The value is one of the three origins (`validate.BUG_ORIGINS`)
    and the source is the unit it came from or a rough date. A supplied origin outside the three,
    or one with no source, is refused with a ValueError naming the allowed values. A missing one
    is never refused (D0726): it is derived, from a critic tag in the title or summary
    (`origin_from_tags`), else pre-existing; its source is any `origin_source` given, else the
    filing date, followed by `validate.DERIVED_ORIGIN_MARK` so a report counts it as unrecorded.
    The filing commands then warn of it (`warn_derived_origin`) once the bug is written."""
    out = dict(fields)
    source = " ".join(prose_value(out, "origin_source").split())
    out.pop("origin_source", None)
    raw = " ".join(prose_value(out, "origin").split())
    allowed = "|".join(_origins())
    if not raw:
        when = str(out.get("date") or date.today().isoformat())
        derived = origin_from_tags(title, out.get("summary"))
        out["origin"] = f"{derived or 'pre-existing'} ({source or when}, {_derived_mark()})"
        return out
    m = _ORIGIN_VALUE_RE.match(raw)
    value = (m.group(1).lower() if m else raw)
    if not m or value not in _origins():
        raise ValueError(f"origin {raw!r} is not one of {allowed} - {ORIGIN_REFUSAL}")
    source = source or " ".join((m.group(2) or "").split())
    if not source:
        raise ValueError(f"origin {value!r} names no source - {ORIGIN_REFUSAL}")
    out["origin"] = f"{value} ({source})"
    return out


def _derived_mark() -> str:
    import validate  # noqa: PLC0415 - validate owns the vocabulary its check reads
    return validate.DERIVED_ORIGIN_MARK


def warn_derived_origin(where: str = "") -> None:
    """Warn, on stderr, that a filer named no origin and one was derived and marked derived. The
    filing commands call it after the bug is written, so a refusal is never preceded by it."""
    print(f"warning: {where}bug named no origin, so one was derived from a review tag in its "
          f"title or summary, else recorded as pre-existing, and marked derived (a run report "
          f"counts it as unrecorded); confirm it, or {ORIGIN_REFUSAL}", file=sys.stderr)


def origin_line(fields: dict) -> str:
    """The `Origin` metadata line, `> **Origin:** <origin> (<source>)`, or `""` when none."""
    value = " ".join(prose_value(fields, "origin").split())
    return f"> **Origin:** {value}\n" if value else ""


def reach_section(fields: dict) -> str:
    """A bug's `## Reach` section: one bullet per path, prose-safed (`_prose_safe`, so a path
    cannot forge a metadata line). Empty when no reach."""
    paths = reach_paths(fields.get("reach"))
    if not paths:
        return ""
    return "## Reach\n\n" + "\n".join(f"- {_prose_safe(p)}" for p in paths) + "\n\n"


def invariant_row(fields: dict) -> str:
    """The invariant criterion, `- [ ] **AC1 (invariant)** <rule>`, or `""` when there is none."""
    inv = " ".join(prose_value(fields, "invariant").split())
    return f"- [ ] **AC1 {INVARIANT_LABEL}** {_prose_safe(inv)}" if inv else ""


def criteria_block(type_: str, fields: dict) -> str:
    """The body of a filed finding's `## Acceptance Criteria` section: the AUTHORED criteria,
    else derived checkboxes, else the stated absence. The one renderer both halves share.

    Authored first, and that order is the whole point. `derived_criteria` returns nothing when
    the author supplied their own - "an authored criterion is never displaced by a derived one" -
    but nothing then rendered them, so the block fell through to the stated absence and wrote
    `nothing here states what fixed would look like` OVER criteria the author had written. That
    is worse than dropping them: the document asserts the opposite of the truth, and the
    engagement floor reads the assertion and agrees."""
    supplied = fields.get("acs") or []
    if isinstance(supplied, str):        # a bare string is ONE criterion, not one per character
        supplied = [supplied] if supplied.strip() else []
    authored = [re.sub(r"^\s*-\s*\[[ xX]\]\s*", "", str(a)).strip()
                for a in supplied]
    authored = [a for a in authored if a]
    # A bug's invariant is its FIRST criterion, so the rule the fix must restore over its whole
    # reach is read before the examples the filer saw; every other criterion numbers after it.
    inv = invariant_row(fields) if type_ == "bug" else ""
    first = 2 if inv else 1
    lead = [inv] if inv else []
    # THE `ACn` MARKER, because `sdlc_md.AC_BULLET_RE` requires it and a bare `- [ ] <prose>`
    # bullet is invisible to `verify_ac`. The writer and the parser disagreed for 400 bugs and
    # nothing detected it, because the failure mode was exit 0 - 311 of 534 bug files printed a
    # line byte-comparable to a clean pass. A criteria block this module writes must be
    # readable by the module that executes it.
    if authored:
        # THE VERIFIER, paired positionally, and NEVER markdown-safed. `_md_safe` backtick-wraps
        # underscored tokens, and a pytest node id is nothing but those - routed through it a
        # selector becomes ``pytest .../`test_x.py`::T::`test_y` ``, which no runner resolves
        # and which under a shell verb is command substitution. `artifact.py`:140 records the
        # same rule for the story path. The criteria text keeps its markdown-safing; only the
        # selector is exempt, because only the selector is executed.
        verifiers = fields.get("verify") or []
        if isinstance(verifiers, str):
            verifiers = [verifiers]
        rows = list(lead)
        for i, a in enumerate(authored):
            rows.append(f"- [ ] **AC{i + first}** {a}")
            sel = str(verifiers[i]).strip() if i < len(verifiers) else ""
            if sel:
                rows.append(f"  - **Verify:** {sel}")
        return "\n".join(rows)
    derived = derived_criteria(type_, fields)
    if derived:
        return "\n".join(lead + [f"- [ ] **AC{n}** {c}" for n, c in enumerate(derived, first)])
    return "\n\n".join(lead + [thin_evidence_note(type_, fields)])


#: A list item at column 0: a criterion, which may hold child items beneath it.
_CRITERION_ITEM_RE = re.compile(r"^(?:[-*+]|\d+[.)])\s")


def scan_prose_acs(text: str) -> list[tuple[int, str, str]]:
    """Every command-shaped pseudo-`Verify:` inside an artefact's Acceptance Criteria section, as
    (1-based line number, the line, the offending command). The read-only counterpart of
    `check_prose_acs`, for the instances already on disk (the validator's warning lane).

    Only a criterion's PROSE is judged, as `check_prose_acs` judges it. An indented line that
    `sdlc_md.VERIFY_RE` (the reader `verify_ac` uses) reads as a Verify line, beneath a criterion
    item, is the check the filer writes there (`- **Verify:** <selector>`) and is skipped; a
    `Verify:` inside the criterion's own line, or on a line not beneath one, or in a form that
    reader does not take (a `*` or `+` bullet), is judged as before."""
    out: list[tuple[int, str, str]] = []
    in_ac = False
    under_criterion = False
    for n, line in enumerate(text.splitlines(), 1):
        if line.startswith("## "):
            in_ac = "acceptance criteria" in line.lower()
            under_criterion = False
            continue
        if not in_ac:
            continue
        if _CRITERION_ITEM_RE.match(line):
            under_criterion = True
        elif line.strip() and not line[0].isspace():
            under_criterion = False  # a paragraph at column 0 ends the criterion's items
        elif under_criterion and (m := sdlc_md.VERIFY_RE.match(line)) and m.group(1):
            continue
        cmd = pseudo_verify(line)
        if cmd:
            out.append((n, line, cmd))
    return out


# --- The non-shell input path, and the hazard report on the one that survives ----------------
#
# Every field of a filed finding used to arrive as a command-line argument, so the caller's shell
# saw it first - and the fields that matter most (`--steps`, `--fix`) are precisely the ones whose
# content is COMMANDS. Inside a double-quoted argument a backtick and a `$(` are command
# substitution, so the prose was executed rather than stored. Twice in one sprint: BG0240 was
# filed with two reproduction commands silently deleted, and BG0242 - a bug about destructive git
# commands - EXECUTED `git commit -a` against the live repository while being filed.
#
# The remedy is a document no shell expands. A FILE rather than stdin, deliberately: a file can be
# re-run, committed as evidence and diffed, and reproducibility is the whole point of moving prose
# off the command line. The flags survive for compatibility - removing them breaks every caller -
# but they gain the report below, because the silent half of the defect is worse than the loud one.

#: Fields a creator may supply in a `--fields-file` document. Shared with `artifact new`, which
#: adds its own (an epic, a persona, verifiers); an unlisted key is REFUSED rather than ignored,
#: so a typo is a message and not a field that quietly went missing.
COMMON_FIELDS_FILE_KEYS: tuple[str, ...] = (
    "title", "summary", "severity", "priority", "ctype", "steps", "fix", "impact",
    "points", "size", "affects", "acs", "options", "recommendation", "parent", "author",
    "date",
    # `verify` pairs positionally with `acs`. It was already in LIST_VALUED_FIELDS - the type
    # rule anticipated it - while the key itself was absent from this tuple, so `load_fields_file`
    # refused it as unknown and there was no route to an executable criterion through the filer
    # at all.
    "verify",
    # A bug's reach (a path list, or one path per line) and its invariant rule.
    "reach", "invariant",
    # A bug's origin (regression, gap or pre-existing) and its source: a unit id or a date.
    "origin", "origin_source",
)
#: The filer's own extra keys. `evidence` is deliberately NOT in the common set: it is the finding
#: filer's record of WHERE a defect was observed, and a key the general creator would accept and
#: then ignore is the silent-loss class the fields-file refusal exists to end.
#: `lens`/`profile`/`audit_run` are here because `load_fields_file` RAISES on any key outside this
#: tuple, and `--fields-file` is the path that does not cross a shell - so it is the one a
#: prose-heavy audit finding has to use.
FIELDS_FILE_KEYS: tuple[str, ...] = (*COMMON_FIELDS_FILE_KEYS,
                                     "mutation_run", "mutation_target", "evidence",
                                     "lens", "profile", "audit_run", "detector_for_lens",
                                     "distinct_from")

#: A document key spelled as the repeatable flag it stands in for (`--ac`, `--option`), read as
#: the canonical plural field. Only where the canonical key is accepted and absent: a document
#: carrying both spellings keeps the flag spelling unknown, so it is refused as before.
FLAG_KEY_ALIASES: dict[str, str] = {"ac": "acs", "option": "options"}

#: The `--fields-file` spelling that means "read the document from stdin" - the family
#: convention, so no writer grows its own.
STDIN_FIELDS_FILE = "-"

#: The prose fields a shell would have expanded. Checked for damage, never rewritten.
HAZARD_FIELDS: tuple[str, ...] = ("title", "summary", "steps", "fix", "impact", "recommendation",
                                  "acs", "options")

# --- post-damage fingerprints -------------------------------------------------------------
# The three shapes above all detect a metacharacter that SURVIVED. The corruptions actually
# suffered are the opposite case: the substitution COMPLETED, so the backticks and everything
# between them are gone and the text carries no metacharacter at all. What it does carry is the
# HOLE - the spacing and punctuation that used to sit around the token. Three marks, each
# measured against four recorded corruptions and against every prose field in this repository's
# own artefacts (tests/test_shell_hazard_rate.py).

#: An inline code span SURVIVED the shell, so it is intact text rather than a hole. It is
#: replaced by one word character before the fingerprints run, or a quoted command line
#: ("find . -name x") reads as a sentence with a hole in it.
_CODE_SPAN = re.compile(r"`[^`]*`")
#: A hole between two words: the shell substituted empty and the spaces that flanked the token
#: closed up into one run.
_COLLAPSED_SPACE = re.compile(r"(?<=\w)  +(?=\w)")
#: A full stop or question mark only ends a clause when what follows is nothing, or a new
#: sentence. Without this, a path (`diff .local/`) or an argument reads as sentence punctuation.
_CLAUSE_END = r"(?:\s*$|\s+[A-Z\"'(\[])"
#: The space that separated a word from the token the shell removed, now sitting against the
#: punctuation that followed it.
_SPACE_BEFORE_PUNCT = re.compile(rf"(?<=\w) +(?:[.?]{_CLAUSE_END}|[,;:]\s)")
#: A preposition takes an object. One left against punctuation names WHAT went missing, so it
#: is reported in place of the generic mark above. Prepositions only - a verb or a noun before
#: punctuation is ordinary English.
_PREPOSITIONS = ("of", "in", "to", "for", "with", "from", "under", "by", "at", "on", "into",
                 "via", "against", "between", "about", "over", "after", "before", "during",
                 "through", "per", "than")
_DANGLING_PREPOSITION = re.compile(
    rf"\b(?:{'|'.join(_PREPOSITIONS)}) +(?:[.?]{_CLAUSE_END}|[,;:]\s)", re.IGNORECASE)


def _follows_a_flag(text: str, idx: int) -> bool:
    """True when the token before `idx` is a command-line flag, so what follows it is that
    flag's ARGUMENT rather than a sentence. `--root .` is a spelling, not a hole."""
    start = max(text.rfind(" ", 0, idx), text.rfind("\n", 0, idx)) + 1
    return text[start:idx].startswith("-")


def _strip_code_blocks(value: str) -> str:
    """Remove fenced (``` / ~~~) and indented (four-space / tab) code blocks from a field value.

    A code block is an ILLUSTRATION quoted in prose, not a command being stored as an argument: its
    column-aligned two-space gaps and its fence markers (an odd run of backticks) are not the marks
    of a shell that ate a field. Scanning them for those marks was the false-positive source that
    reddened the tree-wide catch-rate gate on legitimately-authored artefacts, so they are dropped
    before any fingerprint runs. Detection is unaffected for real command-shaped values, which do
    not arrive fenced or indented."""
    out: list[str] = []
    fence: tuple[str, int] | None = None
    for line in value.splitlines():
        # the ONE shared CommonMark tracker, never a three-character toggle: a toggle released a
        # ````markdown block on its inner ``` and scanned the illustration below it as a value
        fence, is_fence_line = sdlc_md.fence_step(line.lstrip(), fence)
        if is_fence_line or fence is not None:
            continue
        if line.startswith("    ") or line.startswith("\t"):
            continue  # an indented code block - not a stored command
        out.append(line)
    return "\n".join(out)


def substitution_fingerprints(value: str) -> list[str]:
    """What was found in `value` bearing the marks of a command substitution that COMPLETED.

    Empty when clean. Detection only, and one finding per mark: the point is to name the field
    a reader should distrust, not to guess at the words that were removed.

    The limit is measured rather than implied: over the four recorded corruptions these three
    marks catch three. The fourth lost a backticked token from the START of a sentence, which
    leaves grammatical text behind and is undetectable in principle - which is why the
    fields-file path, not this, is the fix."""
    text = _CODE_SPAN.sub("C", _strip_code_blocks(value))
    found: list[str] = []
    if _COLLAPSED_SPACE.search(text):
        found.append("a collapsed double space - a completed command substitution leaves the "
                     "spaces that flanked the token closed up against each other")
    prep = [m for m in _DANGLING_PREPOSITION.finditer(text) if not _follows_a_flag(text, m.start())]
    if prep:
        found.append(f"a preposition left against punctuation ({prep[0].group(0).strip()!r}) - "
                     "the words it governed are what a completed substitution removed")
    # A dangling preposition ALSO matches the generic mark below; reporting both would say the
    # same hole twice, so the specific finding wins over the span it already covers.
    if any(not _follows_a_flag(text, m.start())
           and not any(p.start() <= m.start() < p.end() for p in prep)
           for m in _SPACE_BEFORE_PUNCT.finditer(text)):
        found.append("a space before punctuation - what stood between the two is what a "
                     "completed command substitution removed")
    return found


#: How a field declares that it QUOTES a shell hazard rather than having suffered one. The
#: shape this repo already uses for a recorded exception: an explicit marker the author writes,
#: not a pattern the tool guesses at.
_QUOTING_MARKER = re.compile(r"<!--\s*quotes-shell-hazard:\s*\S.*?-->", re.IGNORECASE | re.DOTALL)


def shell_hazards(fields: dict, keys: tuple[str, ...] | None = None,
                  completed_only: bool = False) -> list[tuple[str, str]]:
    """(field, what was found) for every value bearing the marks of a shell that already ate it.

    Two halves. The SURVIVING metacharacter: an UNBALANCED backtick (the pair's other half, and
    everything between, is gone), a surviving `$(` (substitution the shell did not complete, or
    prose that would be substituted next time), and a TRAILING backslash (a line continuation
    that swallowed what followed). Then the substitution that COMPLETED, leaving no
    metacharacter at all and only the hole where the token was - see
    `substitution_fingerprints`, whose measured limit is recorded with it.

    `keys` names the prose fields to inspect - the finding filer's `HAZARD_FIELDS` by default, or a
    caller's own prose keys (e.g. a sign-off `note`, a goal verdict) so a writer with a different
    field name is not silently unchecked.

    `completed_only` keeps just the second half, the marks of a substitution that completed:
    the marks a refusal may rest on, since a text that reads that way is not one a reader can
    tell from honest prose.

    Detection only. The value is reported, never rewritten: a field quietly repaired is a
    success the tool did not achieve, and the author is the only one who knows what was lost."""
    out: list[tuple[str, str]] = []
    # a list field (`acs`, `options`) is read entry by entry
    held = [(key, val) for key in (keys if keys is not None else HAZARD_FIELDS)
            for val in (fields[key] if isinstance(fields.get(key), list) else [fields.get(key)])]
    for key, val in held:
        if not isinstance(val, str) or not val:
            continue
        # A fenced or indented code block is an illustration, not a stored command: its fence
        # markers and aligned spacing are not the marks of a shell that ate a field. Strip them
        # before every check, so a quoted excerpt no longer reddens the tree-wide catch-rate gate.
        scanned = _strip_code_blocks(val)
        # A field DECLARING that it quotes the hazard is exempt. An artefact documenting the
        # shell-mangling defect necessarily contains the mangled text, so the detector flagged
        # the very report written to explain it - the filing had to be reworded to describe the
        # evidence rather than show it, which is the opposite of what a defect report is for.
        #
        # DECLARED, never inferred: a heuristic guessing which prose is illustrative would
        # exempt the real cases too. The author states it, and the statement is in the field, so
        # a reader meets the exemption at the same place as the hazard.
        if _QUOTING_MARKER.search(scanned):
            continue
        if completed_only:
            out.extend((key, what) for what in substitution_fingerprints(scanned))
            continue
        if scanned.count("`") % 2:
            out.append((key, "an unbalanced backtick - a backtick pair is command "
                             "substitution, and its other half (with everything between) "
                             "is what a shell removes"))
        if "$(" in scanned:
            out.append((key, "a `$(` - command substitution the shell either already ran "
                             "or will run next time this value is passed as an argument"))
        stripped = scanned.rstrip(" \t\n")
        if stripped.endswith("\\") and not stripped.endswith("\\\\"):
            out.append((key, "a trailing backslash - a line continuation swallows whatever "
                             "followed it"))
        out.extend((key, what) for what in substitution_fingerprints(scanned))
    return out


def _flag_name(key: str) -> str:
    """The flag a field arrives by: `--ac` fills `acs`, `--option` fills `options`."""
    return next((flag for flag, field in FLAG_KEY_ALIASES.items() if field == key), key)


def report_shell_hazards(fields: dict, source: str = "the command line",
                         stream=None, keys: tuple[str, ...] | None = None) -> list[tuple[str, str]]:
    """Report, on stderr, every field arriving through a shell already mangled. Returns what it
    found (empty when clean), so a caller can act on it. `keys` is passed through to
    `shell_hazards` so a writer's own prose fields are checked, not only the filer's default set.

    ONE implementation, called by every creator that takes free prose on the command line. Two
    copies of a pattern list drift, and a drifted list is the silent half of this defect all over
    again. A report, not a refusal: refusing would lose the content the author has in hand, and
    the flag path is the compatible one. What must not happen is silence."""
    found = shell_hazards(fields, keys=keys)
    if not found:
        return []
    out = stream if stream is not None else sys.stderr
    print(f"warning: {len(found)} field(s) reached the filer through {source} carrying shell "
          f"metacharacters, or the marks of a substitution that already completed - what is "
          f"stored may already be missing what the shell removed:", file=out)
    for key, what in found:
        print(f"  --{_flag_name(key)}: {what}", file=out)
    print("  Fix: pass the finding as a JSON document instead - `--fields-file finding.json` "
          "with the same field names. Nothing in it crosses a shell, so the text is stored "
          "exactly as written.", file=out)
    return found


def refuse_completed_substitution(flags: dict, tool: str, stream=None) -> bool:
    """True, after naming each field and mark on stderr, when a FLAG-passed field carries the
    marks of a command substitution that completed. The caller then files nothing.

    Only flag values are passed in: a `--fields-file` value crossed no shell, so the same text
    is filed verbatim there. Unbalanced backticks, `$(` and a trailing backslash stay a warning
    (`report_shell_hazards`); only the completed-substitution marks refuse."""
    found = shell_hazards(flags, completed_only=True)
    if not found:
        return False
    out = stream if stream is not None else sys.stderr
    print(f"{tool} refused: {len(found)} flag field(s) carry the marks of a shell substitution "
          f"that already completed, so what would be stored is already missing text:", file=out)
    for key, what in found:
        print(f"  --{_flag_name(key)}: {what}", file=out)
    print("  Fix: pass the field through `--fields-file finding.json` with the same field "
          "names. Nothing in it crosses a shell, so the text is stored exactly as written. "
          "Nothing was filed and no id was allocated.", file=out)
    return True


def resolve_prose_fields(fields_file: str | None, flag_fields: dict,
                         allowed: tuple[str, ...],
                         metadata_keys: tuple[str, ...] | None = None) -> dict:
    """The ONE path a prose-taking writer (critic, close_owed, sprint, ...) uses to obtain its
    free-text fields safely, so every writer routes through the same loader rather than a second
    idiom that could drift.

    With a `--fields-file`: read the JSON document (no value crossed a shell, so the text is stored
    exactly as written) and let it supply the fields; an explicit flag still overrides its key. With
    no fields-file: the flag values DID cross a shell, so any shell metacharacters they carry are a
    swallowed command - report them (non-blocking, the flag path stays compatible). Empty/None flag
    values are dropped before either path. Raises ValueError on a bad fields-file (unreadable, not a
    JSON object, or an unknown key), which the caller turns into a refusal.

    `allowed` is every field the writer accepts - prose AND metadata - so one document can be the
    whole invocation. `metadata_keys` names the fields that are NOT free text (`tags`, `epic`,
    `points`) and so need no shell-hazard check; EVERYTHING ELSE in `allowed` is treated as prose
    and IS checked. The direction is deliberately fail-safe: a key nobody classified stays checked,
    so a prose field a caller forgets to declare is never silently skipped (that unsafe default was
    the `prose_keys` form this replaced). `metadata_keys=None` means the whole allowed set is prose
    - the back-compatible default, so a writer that passed only prose keys as `allowed` is
    unchanged."""
    md = set(metadata_keys or ())
    prose = tuple(k for k in allowed if k not in md)
    flags = {k: v for k, v in flag_fields.items() if v is not None and v != ""}
    # A FLAG value crossed a shell whether or not a --fields-file was also given, so it is hazard-
    # checked either way. The file's OWN values never crossed a shell and are not checked. Check
    # the writer's PROSE keys, not the whole allowed set, or a metadata field a shell cannot mangle
    # would be reported and a `note`/`verdict` prose field could go unchecked.
    report_shell_hazards(flags, keys=prose)
    if fields_file:
        from_file = load_fields_file(fields_file, allowed=allowed)
        # THE PROSE TYPE RULE, applied HERE and never inside `load_fields_file`. This is the one
        # place the free-text keys are known: `allowed` minus `metadata_keys` is the writer's own
        # declaration of which of its fields are prose. The loader itself sees TYPED keys too - a
        # `points` integer, an `acs` list, the numeric `line` three other writers pass through it
        # - and a refusal hoisted into it would refuse every one of those while satisfying
        # nothing this rule exists for.
        _refuse_non_string_prose(fields_file, from_file, prose)
        return {**from_file, **flags}          # an explicit flag wins over the document
    return flags


def load_fields_file(path: Path | str, allowed: tuple[str, ...] = FIELDS_FILE_KEYS) -> dict:
    """Read a `--fields-file` JSON document into a fields dict, or raise ValueError.

    The whole point is that no value here has crossed a shell, so the text is stored exactly as
    written. Refuses an unreadable file, a document that is not an object, and any key outside
    `allowed` - a mistyped key that is silently ignored is the same silent-loss class the file
    exists to end.

    A path of `-` reads the document from STDIN, so a document another process produced reaches
    the writer without being spilled to a temporary file first. The file stays the documented
    default - it can be re-run, committed as evidence and diffed - but a caller holding the text
    in a pipe must not be pushed back onto the flag path, which is the path that loses it."""
    p = "stdin" if str(path) == STDIN_FIELDS_FILE else Path(path)
    try:
        raw = sys.stdin.read() if p == "stdin" else p.read_text(encoding="utf-8")
    except OSError as exc:
        raise ValueError(f"--fields-file {p} cannot be read: {exc}") from exc
    try:
        data = json.loads(raw)
    except ValueError as exc:
        raise ValueError(f"--fields-file {p} is not valid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"--fields-file {p} holds {type(data).__name__}, not a JSON object of "
                         f"field names - e.g. {{\"title\": \"...\", \"steps\": \"...\"}}")
    for flag_key, field in FLAG_KEY_ALIASES.items():
        if flag_key in data and flag_key not in allowed and field in allowed and field not in data:
            data[field] = data.pop(flag_key)
    unknown = sorted(k for k in data if k not in allowed)
    if unknown:
        raise ValueError(f"--fields-file {p} carries unknown field(s): {', '.join(unknown)} - "
                         f"known fields are {', '.join(allowed)}. A key nobody reads is a field "
                         f"that silently went missing, so it is refused rather than ignored")
    _refuse_scalar_for_list(p, data)
    return {k: v for k, v in data.items() if v is not None}


def check_verify_pairing(fields: dict) -> None:
    """Refuse a `verify` entry that pairs with no criterion, before anything is written. Run on
    what an author typed (`file_finding.py file`, `artifact.py new`): a library caller passing a
    blank entry as "no verifier at this position" is read positionally by `criteria_block`.

    `verify` pairs positionally with `acs`, so a blank entry (meant as "no verifier here") was
    skipped and every verifier after it moved up one criterion, and a surplus entry was carried
    by nothing - both at exit 0. Fewer verifiers than criteria stays legal: the criteria past the
    last verifier carry none, which `report_unverifiable_criteria` reports."""
    verify = fields.get("verify")
    if not verify:
        return
    if isinstance(verify, str):
        verify = [verify]
    blank = [n for n, v in enumerate(verify, 1) if v is None or not str(v).strip()]
    if blank:
        raise ValueError(
            f"verify[{blank[0]}] is blank - `verify` pairs positionally with `acs`, so a blank "
            f"entry shifts every verifier after it onto the wrong criterion. List the criteria "
            f"that carry a verifier first, or give each one its own")
    acs = fields.get("acs") or []
    if isinstance(acs, str):
        acs = [acs]
    count = sum(1 for a in acs
                if (str(a.get("text", "")) if isinstance(a, dict) else str(a)).strip())
    if len(verify) > count:
        spare = [str(v) for v in verify[count:]]
        raise ValueError(
            f"{len(spare)} verifier(s) pair with no criterion: {', '.join(spare)} - `verify` "
            f"pairs positionally with `acs`, and there are {count} criteria. Add the criterion "
            f"each one checks, or drop it")


#: The keys a criterion OBJECT in `acs` may carry: `{"id": "AC1", "text": ..., "verify": ...}`.
CRITERION_OBJECT_KEYS: tuple[str, ...] = ("id", "text", "verify")


def criteria_objects(fields: dict) -> dict:
    """`fields` with each criterion object in `acs` read as its `text`, and its `verify` placed
    at the same position of the `verify` list. A plain string criterion is left as it is.

    An object used to reach the renderer as `str(obj)`, so the criterion read as Python repr
    text with no Verify line. An object missing its text, carrying a key outside
    `CRITERION_OBJECT_KEYS`, or carrying a verifier while the document also has a `verify` list
    is refused: there is no one reading of it to store."""
    acs = fields.get("acs")
    if not isinstance(acs, (list, tuple)) or not any(isinstance(a, dict) for a in acs):
        return fields
    texts, sels = [], []
    for n, a in enumerate(acs, 1):
        if not isinstance(a, dict):
            texts.append(a)
            sels.append("")
            continue
        unknown = sorted(k for k in a if k not in CRITERION_OBJECT_KEYS)
        if unknown:
            raise ValueError(f"acs[{n}] carries unknown key(s): {', '.join(unknown)} - a "
                             f"criterion object takes {', '.join(CRITERION_OBJECT_KEYS)}")
        text, sel = a.get("text"), a.get("verify", "")
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"acs[{n}] has no `text` - a criterion object states its "
                             f"criterion as text")
        if not isinstance(sel, str):
            raise ValueError(f"acs[{n}] `verify` is {type(sel).__name__}, not text")
        texts.append(text)
        sels.append(sel.strip())
    if not any(sels):
        return {**fields, "acs": texts}
    if fields.get("verify"):
        raise ValueError("criterion objects in `acs` carry their own `verify` and the document "
                         "also has a `verify` list - give each criterion's verifier once")
    return {**fields, "acs": texts, "verify": sels}


def checklist_block(acs: list, verifiers: list) -> str:
    """A plain `- [ ]` criteria checklist (a CR's, an epic's) with each positional verifier
    beneath its criterion, VERBATIM: a selector is executed, so it is never markdown-safed."""
    rows = []
    for n, a in enumerate(acs):
        rows.append(f"- [ ] {a}")
        sel = str(verifiers[n]).strip() if n < len(verifiers) else ""
        if sel:
            rows.append(f"  - **Verify:** {sel}")
    return "\n".join(rows)


def report_unverifiable_criteria(fields: dict, type_: str = "") -> str:
    """The warning for an AUTHORED criterion carrying no verifier, or `""`. Never raises.

    A criterion nobody can execute is worse than a missing one: it reads as specified to a
    reviewer, to `sprint plan`'s grooming check and to the generated seat brief, and the unit
    then walks to a terminal status on a hand-stamped `Verification depth` with nothing ever
    run. The shipped `verify_ac corpus-scan` counts 51 bug files already in that state.

    REPORTS rather than refuses - the refusal belongs at `sprint plan`, where work is
    committed to rather than captured. Scoped to AUTHORED criteria only. `derived_criteria` writes the scaffold for a finding filed
    with no `--ac` at all, and that path is the ordinary one - refusing it would refuse most
    filings. The rule is "if you state a criterion, state how it is checked", not "every finding
    must arrive with tests".
    """
    supplied = fields.get("acs") or []
    if isinstance(supplied, str):
        supplied = [supplied] if supplied.strip() else []
    authored = [a for a in (str(x).strip() for x in supplied) if a]
    if not authored:
        return
    verifiers = fields.get("verify") or []
    if isinstance(verifiers, str):
        verifiers = [verifiers]
    # Named as the filed body numbers them: a bug's invariant is AC1, so its authored ones
    # start at AC2 (`criteria_block`).
    first = 2 if type_ == "bug" and invariant_row(fields) else 1
    missing = [i + first for i, _ in enumerate(authored)
               if i >= len(verifiers) or not str(verifiers[i]).strip()]
    if missing:
        return (
            f"warning: {len(missing)} authored criterion/criteria carry no verifier "
            f"(AC{', AC'.join(str(m) for m in missing)}). Supply one per criterion "
            f"with `--verify <selector>`, repeatable and paired positionally with `--ac`, or "
            f"the `verify` key in --fields-file. A criterion nobody can execute reads as "
            f"specified to every reader. `sprint plan` REFUSES a unit whose criteria carry NO "
            f"verifier at all; a unit where only SOME are bare is planned, so the criteria "
            f"below it are the ones nobody will run.")
    return ""


#: Fields every fields-file reader treats as a LIST. A scalar here is not a near-miss: Python
#: iterates a string's CHARACTERS, so one Verify expression became one letter per criterion and
#: the artefact was written, indexed and reported created. The keys are validated; the types
#: were not, and the damage was visible only by reading the rendered file.
LIST_VALUED_FIELDS = ("acs", "verify", "options", "affects_list", "steps_list")


def _refuse_scalar_for_list(where, data: dict) -> None:
    """Refuse a scalar supplied where a list is expected, naming the field and both types.

    Refusing rather than coercing, on this module's own stated rule: a key nobody reads is a
    field that silently went missing, and a character-sliced value is that failure one level
    down. A writer who means one item can write a one-item list.
    """
    wrong = [(k, type(data[k]).__name__) for k in LIST_VALUED_FIELDS
             if k in data and data[k] is not None and not isinstance(data[k], (list, tuple))]
    if wrong:
        detail = "; ".join(f"`{k}` is a {kind}, not a list" for k, kind in wrong)
        raise ValueError(
            f"--fields-file {where} supplies a scalar where a list is expected: {detail}. A "
            f"string here is ITERATED rather than stored - one value becomes one character per "
            f"item - so it is refused. Write a one-item list if you mean one item")


#: The `--fields-file` keys that are NOT free text, so the prose type rule below leaves them
#: alone. `points` arrives as an integer from a document and as a string from the flag; the
#: three list-valued keys have their own refusal above. Everything else a writer declares is
#: prose, and the direction is fail-safe on purpose: a key nobody classified is CHECKED, so a
#: prose field somebody forgets to name here is never silently exempted.
FIELDS_FILE_TYPED_KEYS: tuple[str, ...] = ("points", "acs", "verify", "options", "reach")
#: The free-text half of the filer's own key set - what `cmd_file` holds to the rule.
FIELDS_FILE_PROSE_KEYS: tuple[str, ...] = tuple(k for k in FIELDS_FILE_KEYS
                                               if k not in FIELDS_FILE_TYPED_KEYS)


def _refuse_non_string_prose(where, data: dict, prose) -> None:
    """Refuse a non-string supplied for a free-text field, naming the field and its type.

    The sibling of `_refuse_scalar_for_list`, for the opposite mistake, and refusing for the
    same reason: coercion is what turns a typo into a record nobody can read back. `str(False)`
    is the text `False`, so accepting a boolean would store `False` as somebody's rationale -
    worse than refusing it, because it reads as an authored sentence afterwards.

    The guard this replaces was `str(x.get(k) or "").strip()`, which reads EVERY falsey value as
    an absent field: a `false`, a `0` and an empty string were indistinguishable from a key the
    document never carried, so the writer reported a field missing while naming a key the file
    plainly contains. Where the value reached a string method instead, it raised `AttributeError`
    with a traceback, which is neither a refusal nor a name.
    """
    wrong = [(k, type(data[k]).__name__) for k in prose
             if k in data and data[k] is not None and not isinstance(data[k], str)]
    if wrong:
        detail = "; ".join(f"`{k}` is {kind}, not text" for k, kind in wrong)
        raise ValueError(
            f"--fields-file {where} supplies a non-string where free text is expected: {detail}. "
            f"Refused rather than coerced: coercing a boolean stores the word False as somebody's "
            f"authored sentence, and the guard it used to meet reported the field MISSING from a "
            f"document that plainly carries it. Quote the value if you meant the text")


def prose_value(fields: dict, key: str) -> str:
    """A free-text field's text, PRESENCE-tested, or `""` when the document omits it.

    The replacement for `str(fields.get(key) or "").strip()`, and the difference is the whole
    point: `or ""` tests TRUTH, so every falsey value collapses into the same answer as an
    absent key. A field is absent when it is absent. Non-strings are refused upstream, where the
    document is read and where the field names are known, so nothing here has to guess.
    """
    value = fields.get(key)
    return "" if value is None else str(value).strip()


def index_template_path(type_: str) -> Path:
    return Path(__file__).resolve().parent.parent / "templates" / "indexes" / f"{type_}.md"


def write_empty_index(idx: Path, tmpl: Path, today: str) -> bool:
    """Materialise an empty `_index.md` at `idx` from index template `tmpl` when missing.

    The single index-writer both bootstrap paths share - `ensure_index` (pipeline types) and
    `artifact._ensure_meta_index` (retro/review/handoff) - so the render is identical for
    every index. Yields a clean *empty* index: template comment stripped, `last_updated`
    stamped, summary counts zeroed, data-table headers kept (so `append_index_row` works),
    template sample rows/headings dropped (real content never carries `{{ }}`), and any double
    blank a dropped mid-body sample row would leave collapsed to one (MD012). Idempotent:
    never clobbers an existing index, and a no-op when the template is missing. Returns True
    iff it created the file."""
    if idx.exists():
        return False
    if not tmpl.exists():
        return False
    text = tmpl.read_text(encoding="utf-8")
    text = re.sub(r"^<!--.*?-->\n+", "", text, count=1, flags=re.DOTALL)  # strip template comment
    text = text.replace("{{last_updated}}", today)
    text = re.sub(r"\{\{[a-z_]*count\}\}", "0", text)  # zero the summary counts
    lines = [ln for ln in text.splitlines() if "{{" not in ln]  # drop sample rows/headings
    # Dropping a sample line that sat between two blanks leaves a double blank line (MD012);
    # collapse any run of blanks to one so the fresh index lints clean from creation.
    collapsed: list[str] = []
    for ln in lines:
        if not ln.strip() and collapsed and not collapsed[-1].strip():
            continue
        collapsed.append(ln)
    idx.parent.mkdir(parents=True, exist_ok=True)
    sdlc_md.atomic_write(idx, "\n".join(collapsed).rstrip() + "\n")
    return True


def ensure_index(repo_root: Path | str, type_: str, today: str) -> bool:
    """Create `<dir>/_index.md` from `templates/indexes/<type>.md` when missing.

    The canonical pipeline-index bootstrap, shared by `artifact new` (lazy, first-use) and
    `init` (front-loaded). Delegates the render to `write_empty_index` (also used by
    `artifact._ensure_meta_index`), so every fresh index - pipeline or meta - is written the
    same way. Idempotent: never clobbers an existing index. Returns True iff it created the
    file."""
    idx = Path(repo_root) / sdlc_md.ARTIFACT_TYPES[type_][0] / "_index.md"
    return write_empty_index(idx, index_template_path(type_), today)


def _slug(title: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return "-".join(s.split("-")[:8]) or "untitled"


def _next_number(repo_root: Path, type_: str) -> int:
    # Honour local files, lingering index rows, and origin/main - never re-issue an id
    # that exists only on the remote or as a stale index row.
    return next_id.allocate_number(type_, repo_root)


# Provenance stamp - marks this artifact as tool-created, same as
# `artifact new`, so `provenance check` no longer false-flags filer-created artifacts.
_STAMP = "> **Created-by:** sdlc-studio file\n"


def _stamp(f: dict) -> str:
    """The provenance stamp plus the typed authorship of record. `Raised-by` is resolved from
    `--author` at creation (defaulting to the invoking agent), so a filed artefact never opens
    failing the schema-v3 authorship rule."""
    stamp = _STAMP + f"> **Raised-by:** {f.get('_raised_by') or sdlc_md.DEFAULT_AGENT_AUTHOR}\n"
    if str(f.get("provenance") or "").strip():
        stamp += f"> **Provenance:** {str(f['provenance']).strip()}\n"
    if f.get("_batch"):
        # WHERE this finding was raised, so its cost is priced against the batch that caused it
        # rather than read as close overhead. An absence is stated, not omitted.
        stamp += f"> **Raised-in-batch:** {f['_batch']}\n"
    return stamp


def _raised_in_batch(root: Path) -> str:
    """The `Raised-in-batch` stamp of a finding no caller named a batch for: the id of the run
    open at `root` (`<run id> - raised during the run, <moment>`), or, with none open or the
    run state unreadable, `none open - raised outside a delivery batch, <moment>`. The moment
    of filing is the last token either way."""
    from lib import run_state  # noqa: PLC0415 - read only here, as the other callers import it
    try:
        state = run_state.read(root)
    except run_state.RunStateError:
        state = {}  # an unreadable state names no run; filing is not the place to refuse it
    moment = sdlc_md.now_iso8601()
    if state.get("outcome") == run_state.RUNNING and state.get("run_id"):
        return f"{state['run_id']} - raised during the run, {moment}"
    return f"none open - raised outside a delivery batch, {moment}"


def _rev_author(f: dict) -> str:
    """The Revision History Author cell: the name of the authorship of record, resolved from
    `--author` (and defaulting to the invoking agent). The filer records who raised the
    artefact, never a hardcoded literal."""
    return sdlc_md.authorship_name(f.get("_raised_by") or f.get("author"))


def rev_row(today: str, f: dict, change: str) -> str:
    """The opening Revision History row an artefact is born with - the one writer both creation
    paths share. Built through `join_row`, so a `|` in an author's name is escaped rather than
    silently opening a fourth column and swallowing the Change cell."""
    return sdlc_md.join_row([today, _rev_author(f), change])


def _md_safe_criteria(block: str) -> str:
    """`_md_safe` over a criteria block, EXEMPTING the `- **Verify:**` selector on each line.

    The block is markdown-safed as a whole, which is right for criterion prose and fatal for a
    selector: `_md_safe` backtick-wraps underscored tokens, and a pytest node id is nothing but
    those, so the line came out as ``pytest .../`test_x.py`::T::`test_y` `` - a selector no
    runner resolves and, under a shell verb, command substitution. `artifact.py`:140 records the
    same rule for the story path.

    Only the text AFTER the marker is exempt. The criterion above it still gets safed, because
    it is prose and an unbackticked `_` there is markdown emphasis.
    """
    out = []
    for line in block.split("\n"):
        marker = "  - **Verify:** "
        if line.startswith(marker):
            out.append(marker + line[len(marker):])
        else:
            out.append(_md_safe(line))
    return "\n".join(out)


def _md_safe(text) -> str:
    """Backtick-wrap bare snake_case/dunder identifier tokens in free prose so an unbackticked
    `_` is not read as markdown emphasis (MD037/MD049/MD050) - the filer must not mint
    lint-red artefacts. Only text OUTSIDE existing code spans is touched, so an
    already-backticked token is left alone. A leading-underscore name with no second underscore
    (`_check`) is a token too: two on one line read as emphasis (MD037). (Reversed-link shapes
    like `)[1]` are a rarer residual, noted in the CR.)

    A bare http(s) URL is code-spanned first (`_code_urls`), so the token pass below sees it
    inside a span and leaves its underscores alone; one that touches an author's span is an
    angle-bracket autolink instead, so no span of ours touches the author's. A link or image destination is left as
    written too, since a backtick inside it breaks the link, when it reads as a path or URL
    (`_LINK_DEST_RE`): it holds no whitespace and holds a `/`, `.`, `#` or `:`, or it sits in
    angle brackets, and a quoted title after it is kept with it. Any other bracket before a
    parenthetical, such as `handlers[kind](_row, _seat)`, is prose and safed whole. The link
    text before a destination is safed as prose."""
    parts = _code_urls(text).split("`")
    for i in range(0, len(parts), 2):  # even indices are outside backtick spans
        pieces = _LINK_DEST_RE.split(parts[i])  # odd pieces are link destinations
        last = len(pieces) - 1 - (len(pieces) - 1) % 2  # the last piece outside a destination
        pieces[0::2] = [_wrap_tokens(p, at_start=i > 0 and k == 0,
                                     at_end=i < len(parts) - 1 and 2 * k == last)
                        for k, p in enumerate(pieces[0::2])]
        parts[i] = _escape_lone_bold("".join(pieces), after_span=i > 0,
                                     before_span=i < len(parts) - 1)
    return "`".join(parts)


#: A `**` standing alone between whitespace (or a text edge): no emphasis opens or closes on it,
#: and markdownlint's MD037 reads two of them as spaces inside emphasis markers. A `**bold**`
#: pair and a `**Field:**` declaration have a non-space beside the marker, so they never match.
_LONE_BOLD_RE = re.compile(r"(?<!\S)\*\*(?!\S)")


def _escape_lone_bold(text: str, after_span: bool = False, before_span: bool = False) -> str:
    """`text` with each lone `**` backslash-escaped. `text` is prose outside code spans;
    `after_span` and `before_span` say a code span sits against its start or end, so a marker
    touching the span is not alone."""
    edged = ("x" if after_span else " ") + text + ("x" if before_span else " ")
    return _LONE_BOLD_RE.sub(r"\\*\\*", edged)[1:-1]


def _wrap_tokens(piece: str, at_start: bool, at_end: bool) -> str:
    """`_MD_TOKEN_RE` over one piece of prose outside code spans, each token as a code span, with
    no span of ours touching another span or a backtick of the author's. `at_start` and `at_end`
    say a code span sits against the piece's start or end: a token reaching that edge is left
    bare, since a span written against one renders as one span holding literal backticks. Two
    spans of ours left touching inside the piece (`open_x(` and a path after it) are merged. A
    piece holds no backtick of the author's, so every "``" in it is two of ours. An autolink in
    angle brackets (`_ANGLE_URL_RE`) is written as it is: a span inside one breaks the link."""
    runs = _ANGLE_URL_RE.split(piece)  # odd runs are autolinks
    last = len(runs) - 1 - (len(runs) - 1) % 2
    runs[0::2] = [_wrap_run(r, at_start and k == 0, at_end and 2 * k == last)
                  for k, r in enumerate(runs[0::2])]
    return "".join(runs).replace("``", "")


def _wrap_run(run: str, at_start: bool, at_end: bool) -> str:
    """`_MD_TOKEN_RE` over one run of `_wrap_tokens`' piece, with its edge rules."""
    def wrap(m: re.Match) -> str:
        wrapped = _wrap_token(m)
        if (at_start and m.start() == 0) or (
                at_end and m.end() == len(run) and wrapped.endswith("`")):
            return m.group(0)
        return wrapped

    return _MD_TOKEN_RE.sub(wrap, run)


def _wrap_token(m: re.Match) -> str:
    """One identifier token as a code span, its trailing full stops and any `)` that closes no
    `(` inside it left outside, where they were the sentence's punctuation. A call keeps the
    parentheses it opens and closes itself (`resolve_canonical(x)`)."""
    token, tail = m.group(1), ""
    while token[-1] == "." or (token[-1] == ")" and token.count(")") > token.count("(")):
        token, tail = token[:-1], token[-1] + tail
    return f"`{token}`{tail}"


#: A markdown link or image destination after its link text's `]`: either one in angle brackets,
#: or one holding no whitespace that reads as a path or URL by holding a `/`, `.`, `#` or `:`,
#: then an optional quoted title, then its `)`. A destination holds no whitespace outside angle
#: brackets (CommonMark), so `handlers[kind](_row, _seat)` stays prose.
_LINK_DEST_RE = re.compile(
    r"(\]\((?:<[^<>\n]*>|(?=[^\s)]*[/.#:])[^\s)]+)"
    r"(?:[^\S\n]+(?:\"[^\"\n]*\"|'[^'\n]*'))?\))")


#: An http(s) autolink in angle brackets, as `_code_url` writes one beside an author's span.
_ANGLE_URL_RE = re.compile(r"(<https?://[^\s<>`]+>)", re.IGNORECASE)


#: A bare http(s) URL: not after a letter or digit (no autolink starts there), not inside
#: `<...>` (already an autolink) and not as a `](...)` link destination, where a backtick would
#: break the link. It stops at whitespace, `<`, `>` and a backtick.
_BARE_URL_RE = re.compile(r"(?<![A-Za-z0-9<])(?<!\]\()https?://[^\s<>`]+", re.IGNORECASE)


def _code_url(m: re.Match, at_start: bool = False, at_end: bool = False) -> str:
    """One bare URL as a code span, its trailing sentence punctuation and any unbalanced `)`
    left outside, where they were punctuation rather than part of the address. A trailing
    backslash is the author's escape of the character after the URL (`a\\;`), so it stays
    outside the span too: inside it, the span would close on an escaped backtick. A backslash
    inside the address is kept.

    `at_start` and `at_end` say an author's code span sits against the match's start or the
    string's end. A span of ours there would touch the author's and render as one broken span,
    so the URL is written as an autolink in angle brackets instead, which markdownlint's MD034
    accepts and which touches no span. A URL with sentence punctuation after it does not reach
    the author's span, so it stays a code span."""
    url, tail = m.group(0), ""
    while url[-1] in ".,;:!?*_~'\"\\" or (url[-1] == ")" and url.count(")") > url.count("(")):
        url, tail = url[:-1], url[-1] + tail
    touches = (at_start and m.start() == 0) or (at_end and not tail and m.end() == m.endpos)
    return f"<{url}>{tail}" if touches else f"`{url}`{tail}"


def _code_urls(text) -> str:
    """Code-span each bare http(s) URL outside an existing code span, because markdownlint's
    MD034 (no bare URLs) refuses one left bare. A URL already in backticks, in `<...>` or a
    link destination is left as written."""
    parts = str(text).split("`")
    for i in range(0, len(parts), 2):  # even indices are outside backtick spans
        after, before = i > 0, i < len(parts) - 1  # an author's span sits against the part's edge
        parts[i] = _BARE_URL_RE.sub(
            lambda m, a=after, b=before: _code_url(m, a, b), parts[i])
    return "`".join(parts)


#: A token after `\` is left alone: `\_name` is already escaped, and a backtick after the
#: backslash would be escaped in turn, leaving an unbalanced span (MD038). The leading-underscore
#: shape also skips a token after `/` or `#`, which is a URL path, link target or anchor. The
#: first shape is a path, holding an underscore inside a word (`tools/tests/test_x.py`,
#: `src/my_pkg/main.py`): a rooted one (`/abs`, `~/`, `$HOME/`) with one or more segments after
#: its root (`/tmp_dir`, `~/my_file.txt`), or an unrooted one of two or more. It is
#: one span and never a directory followed by a spanned file name. It starts only where no path
#: character, backtick, backslash, `)` or `]` precedes it, so no start can fall inside another
#: path's run (the scan stays linear in the length of the prose) and a slash after a call or an
#: index (`unit_cost()/attempts_of`) is no root. A path right after an open bracket that a
#: preceding identifier took (`open_x(/tmp_dir`) leaves two spans touching, and `_md_safe` merges
#: them into one.
_MD_TOKEN_RE = re.compile(
    r"((?<![\w`\\/~$.\-)\]])(?=[\w.\-~$/]*?[A-Za-z0-9.\-]_)"
    r"(?:(?:~|\$[A-Za-z_]\w*)?/(?:[\w.\-]+/)*[\w.\-]+|(?:[\w.\-]+/)+[\w.\-]+)"
    r"|(?<![\w`\\])[A-Za-z_][\w.]*_[\w().\[\]]*"
    r"|(?<![\w`\\])(?<![/#])_[A-Za-z]\w*(?:\.\w+)*)")


# The `**Field:**` declaration shape at either place `extract_field` anchors a field: a line
# start (optional blockquote `>`) OR an inline ` · `-separated run. Both the anchor tokens AND
# the whitespace class are mirrored, so the escape covers exactly what `extract_field` can read
# - no wider (a `**bold:**` mid-sentence, anchored to neither, is left untouched), no narrower.
# `[^\S\n]` is all of `\s` (NBSP, thin space, form feed, ...) EXCEPT newline, matching
# `extract_field`'s `\s*` on a single line while never crossing a line in a multiline body (a
# `·\n**Field:**` run is caught by the line-start branch instead, since the field opens a line).
_META_DECL_RE = re.compile(r"(?m)((?:^>?|·)[^\S\n]*)\*\*([^*\n]+:)\*\*")


def _prose_safe(text) -> str:
    """`_md_safe`, plus a guard against a multi-line prose field inventing a metadata line.

    A prose field (summary/steps/fix/impact/recommendation) is multi-line by design, so it is
    not refused. But a line inside it shaped like `> **Waived:** yes` would be read by
    `extract_field` (and a human) as a provenance stamp the head never declared. The bold
    delimiters of such a line are escaped, so it renders as literal `**Field:**` text and no
    longer parses as a declaration; the author's words are kept verbatim, nothing is dropped."""
    return _META_DECL_RE.sub(r"\1\\*\\*\2\\*\\*", _md_safe(text))


def _steps_safe(text: str) -> str:
    """A Steps to Reproduce value as its author wrote it, with three exceptions, so a repro
    command copied out of the filed bug still runs unless it holds a lone glob `**` (the first).
    `_prose_safe` back-ticks underscored names, and inside a shell command a backtick is command
    substitution, so no line here is told apart as a command or prose: no backtick, fence, list
    marker or indentation is added and no prompt is dropped. The three exceptions do not tell a
    command from prose either:

    - a lone `**` between spaces on a line outside any fenced block and outside its inline code
      spans is backslash-escaped, since markdownlint reads one as spaces inside emphasis
      markers (MD037). A command line holding a glob `**` (`ls ** | wc -l`) reads
      `ls \\*\\* | wc -l` once filed, which a shell runs with a literal pair of asterisks; the
      same holds of a line indented as a code block under a step, since only a fence marks a
      command here. A fenced block is the author's, as written;
    - the metadata-line guard `_prose_safe` applies (`_META_DECL_RE`) runs over the whole value,
      inside a fenced block the author wrote too, since `extract_field` reads a `**Field:**`
      declaration there as readily as outside: that declaration's bold markers are escaped;
    - a fenced block the author left open, as the shared fence reader reads it
      (`sdlc_md.fence_step`), is closed after the value on its own marker and run length, so it
      cannot swallow the sections below. A line opening on a backtick run with another backtick
      after it is inline code (CommonMark), so it opens no block."""
    fence = None  # the (marker, run length) of the author's open fenced block
    lines = text.split("\n")
    for n, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("```") and "`" in stripped.lstrip("`"):
            continue  # inline code opens no block, and in one is no closer (a closer carries nothing)
        was_open = fence is not None
        fence = sdlc_md.fence_step(stripped, fence)[0]
        if not was_open and fence is None:
            lines[n] = _escape_lone_bold_outside_spans(line)  # prose, not an author's block
    text = "\n".join(lines)
    if fence:
        text += "\n" + fence[0] * fence[1]
    return _META_DECL_RE.sub(r"\1\\*\\*\2\\*\\*", text)


def _escape_lone_bold_outside_spans(line: str) -> str:
    """`_escape_lone_bold` over the parts of one line that sit outside its code spans."""
    parts = line.split("`")
    for i in range(0, len(parts), 2):
        parts[i] = _escape_lone_bold(parts[i], after_span=i > 0, before_span=i < len(parts) - 1)
    return "`".join(parts)


def _field_safe(key: str, text) -> str:
    """The markdown-safing one prose field takes: `_steps_safe` for the Steps to Reproduce,
    written as its author gave it so its commands stay runnable, and `_prose_safe` for every
    other field."""
    return _steps_safe(text) if key == "steps" else _prose_safe(text)


def _affects_line(f: dict) -> str:
    """The `Affects` metadata line: the files this unit will touch, as the planner reads them
    (`sdlc_md.affects_files` parses this exact field). Written only when declared - an absent
    field is honestly absent, and for a bug the creator refuses to get that far."""
    val = str(f.get("affects") or "").strip().strip(",")
    return f"> **Affects:** {val}\n" if val else ""


def _evidence_line(f: dict) -> str:
    """The `Evidence` metadata line: WHERE the finding was observed - a review, a transcript, a
    log, a file and line.

    A separate field from `Affects` on purpose. `Affects` is the sprint FOOTPRINT the planner
    reads, so a filer who wrote the evidence location into it declared a footprint that is not
    where any code will change: the collision analysis then groups the unit by the wrong surface.
    Losing the trace instead would be no better, so it is recorded here, where nothing reads it as
    a file the fix will touch. It is markdown-safed as the prose is (`_md_safe`): a bare URL or
    an underscored identifier in it is code-spanned, and the rest is kept as written."""
    val = _md_safe(str(f.get("evidence") or "").strip())
    return f"> **Evidence:** {val}\n" if val else ""


#: The Root Cause section an escaped bug is born with. A statement rather than a `{{slot}}`, so
#: the bug validates while the cause is unwritten; `transition.py` holds it short of Fixed until
#: the section says something else. Both creators write it through `root_cause_section`.
ROOT_CAUSE_SCAFFOLD = ("_Not yet written: why this defect got through the review of the unit "
                       "that shipped it, and what would have caught it._")


class EscapeRefused(ValueError):
    """An escape the project cannot trace: no release, a release or unit that does not resolve,
    or escape fields on a bug that was not marked escaped. Both CLIs exit 2 on it."""


def changelog_names_release(root: Path | str, name: str) -> bool:
    """True when CHANGELOG.md carries a heading naming the version, with or without its leading
    `v`. Only words a refusal: a release is accepted by its git tag alone."""
    log = sdlc_md.read_text_safe(Path(root) / "CHANGELOG.md") or ""
    bare = re.escape(name[1:] if name[:1] in "vV" else name)
    return bool(re.search(rf"^##+\s*\[?v?{bare}\]?(\s|$)", log, re.M | re.I))


def check_escape(root: Path | str, type_: str, f: dict) -> dict:
    """The escape fields resolved, or raise `EscapeRefused` naming what is missing or does not
    resolve. Run by both creators before an id is allocated, so a refused escape writes nothing.

    A bug supplying none of the three fields is returned untouched: an ordinary bug is created
    exactly as it was. An escape must name its release (`--shipped-in`), which must resolve to a
    git tag through `escape.release_tag`, the resolver the trace reads by, and is stored in the
    tag's spelling; a version only CHANGELOG.md names is refused, since the trace could never
    read it. The unit that let it through (`--escaped-via`) is optional at filing, since
    `escape.py trace` proposes it, but when named it must be a story or bug on disk, and a unit
    no commit of the release names draws a note on stderr: the trace's confirm step will refuse
    it."""
    shipped = str(f.get("shipped_in") or "").strip()
    via = str(f.get("escaped_via") or "").strip()
    if not (f.get("escaped") or shipped or via):
        return f
    if type_ != "bug":
        raise EscapeRefused(f"--escaped records a bug that reached production; a {type_} "
                            f"does not escape")
    if not f.get("escaped"):
        raise EscapeRefused("--shipped-in and --escaped-via describe an escape: pass --escaped "
                            "with them, or drop them")
    if not shipped:
        raise EscapeRefused("--escaped needs --shipped-in, the release the defect shipped in: "
                            "an escape with no release is a trace that points nowhere")
    import escape  # noqa: PLC0415 - deferred: only an escaped bug asks, and the trace owns it
    tag = escape.release_tag(root, shipped)
    if tag is None:
        if changelog_names_release(root, shipped):
            raise EscapeRefused(
                f"--shipped-in {shipped} names a CHANGELOG.md release with no git tag behind "
                f"it in either spelling, and the trace needs a tag: `escape.py trace` reads the "
                f"units a release shipped from its tag, so this escape could never be traced. "
                f"Tag the release, or name the tag it shipped under")
        raise EscapeRefused(f"--shipped-in {shipped} names no tag or release in this project "
                            f"(no git tag and no CHANGELOG.md heading of that version)")
    if via:
        found = sdlc_md.find_by_id(Path(root), via)
        if not found or found[1] not in ("story", "bug"):
            raise EscapeRefused(f"--escaped-via {via} names no unit on disk: name the story or "
                                f"bug that shipped the defect, or leave it to `escape.py trace`")
        via = sdlc_md.extract_record_id(found[0].stem) or via
        shipped_units = {sdlc_md.norm_id(u) for u in escape.release_units(Path(root), tag)}
        if sdlc_md.norm_id(via) not in shipped_units:
            print(f"note: --escaped-via {via} is not a unit release {tag} shipped (no commit of "
                  f"the release names it), so `escape.py trace --confirm {via}` will refuse it. "
                  f"Name the unit that release shipped, or leave --escaped-via to the trace",
                  file=sys.stderr)
    return {**f, "escaped": True, "shipped_in": tag, "escaped_via": via}


def escape_lines(f: dict) -> str:
    """The `Escaped`, `Shipped-in` and `Escaped-via` metadata lines of an escaped bug, written
    only when `check_escape` has marked it escaped; `Escaped-via` only when a unit is named."""
    if f.get("escaped") is not True:
        return ""
    via = str(f.get("escaped_via") or "").strip()
    return (f"> **Escaped:** yes\n> **Shipped-in:** {f['shipped_in']}\n"
            + (f"> **Escaped-via:** {via}\n" if via else ""))


def root_cause_section(f: dict) -> str:
    """The scaffolded Root Cause section of an escaped bug, or nothing for any other."""
    return f"## Root Cause\n\n{ROOT_CAUSE_SCAFFOLD}\n\n" if f.get("escaped") is True else ""


def _mutation_link_lines(f: dict) -> str:
    """The `Mutation-run` / `Mutation-target` metadata lines: which mutation run raised this
    finding, and which file the mutant sat in.

    A survivor is a hypothesis until somebody files it, and nothing on disk connected the two
    before: RUN-01KY03GS raised three survivors, two became bugs, and the link had to be
    reconstructed from memory. It is cheap to record at filing time and impossible to
    reconstruct afterwards, so it is recorded here or not at all."""
    run = str(f.get("mutation_run") or "").strip()
    if not run:
        return ""
    target = str(f.get("mutation_target") or "").strip()
    return (f"> **Mutation-run:** {run}\n"
            + (f"> **Mutation-target:** {target}\n" if target else ""))


def check_mutation_run(repo_root: Path | str, fields: dict) -> dict:
    """Resolve a `mutation_run` attribution before anything is minted, or refuse.

    Returns the fields with `mutation_target` filled in from the run's own surface when the
    caller did not name one. A run the series does not hold is REFUSED by name: an artefact
    stamped with an unresolvable run id claims a provenance nobody can check, and yield counted
    from it would be counted against a run that never happened."""
    run = prose_value(fields, "mutation_run")
    if not run:
        return fields
    sdlc_md.require_single_line("mutation_run", run)
    import mutation  # noqa: PLC0415 - local: the filer reads the series, it does not own it
    row = mutation.series_row(repo_root, run)
    if row is None:
        raise ValueError(
            f"no mutation run {run} in {mutation.series_path(repo_root)} - refusing to stamp a "
            "finding with a run nobody recorded. Run `mutation.py run` first, or file without "
            "--mutation-run; a yield counted from an unresolvable id is counted against a run "
            "that never happened")
    target = prose_value(fields, "mutation_target")
    if not target:
        target = ", ".join(str(t) for t in (row.get("targets") or []))
    sdlc_md.require_single_line("mutation_target", target)
    return {**fields, "mutation_run": run, "mutation_target": target}


def _audit_attribution_lines(f: dict) -> str:
    """The `Audit-lens` / `Audit-profile` / `Audit-run` metadata lines.

    Beside `Raised-by` rather than inside it: 108 findings already hide a run id in that line's
    prose, which means counting a class across runs needs a regex over free text instead of a
    field read. Recorded at filing time because the filer is the only thing that knows.
    """
    lens = str(f.get("lens") or "").strip()
    if not lens:
        return ""
    profile = str(f.get("profile") or "").strip()
    run = str(f.get("audit_run") or "").strip()
    return (f"> **Audit-lens:** {lens}\n"
            + (f"> **Audit-profile:** {profile}\n" if profile else "")
            + (f"> **Audit-run:** {run}\n" if run else ""))


def _distinct_from_line(f: dict) -> str:
    """The `Distinct-from` metadata line: the artefacts the filer ruled this finding distinct
    from, as `resolve_distinct_from` canonicalised them. Written only when a ruling was given."""
    val = prose_value(f, "distinct_from")
    return f"> **Distinct-from:** {val}\n" if val else ""


def _detector_for_lens_line(f: dict) -> str:
    """The `Detector-for-lens` metadata line: this unit exists to BUILD a detector for that lens.

    Deliberately OUTSIDE the lens/profile/run triple. The unit is about one lens across TWO runs,
    so it has no single `--audit-run`; under all-or-none it would have to file with none of the
    three, and `detector-owed`'s own output would then be unattributable and invisible to the next
    run. A distinct field also makes the idempotence check EXACT - matching on a title substring
    would re-file the same unit the moment anyone reworded it.
    """
    lens = str(f.get("detector_for_lens") or "").strip()
    return f"> **Detector-for-lens:** {lens}\n" if lens else ""


#: Overrides where the lens-pack lookup below reads `templates/audit-profiles/` from - this
#: directory instead of the skill's own. A test proving a stub or duplicate pack (an expected,
#: half-written state per `reference-audit.md#audit-extend`) points this at a per-test temporary
#: copy instead of writing into the shipped folder, which under pytest-xdist made a sibling
#: worker's pack ambiguous for every other worker's lens lookup.
AUDIT_PACKS_SKILL_DIR_ENV = "SDLC_AUDIT_PACKS_SKILL_DIR"


def _audit_packs_skill_dir() -> Path | None:
    """The override `AUDIT_PACKS_SKILL_DIR_ENV` names, or `None` for the shipped default."""
    override = os.environ.get(AUDIT_PACKS_SKILL_DIR_ENV, "").strip()
    return Path(override) if override else None


def check_audit_attribution(repo_root: Path | str, fields: dict) -> dict:
    """Resolve a lens / profile / audit-run attribution before anything is minted, or refuse.

    Runs PRE-MINT, beside `check_mutation_run`: a `raise` here happens before the advisory lock is
    taken and before an id is allocated, so a refusal costs no id and holds no cross-process lock
    while it parses packs.

    ALL THREE OR NONE, never some - except that `profile` is DERIVED. A lens name resolves to
    exactly one profile, so demanding the profile is asking for input the operator can get wrong;
    supplied, it is cross-checked, and a lens/profile MISMATCH is refused, which all-three-or-none
    cannot catch. A filing carrying none of the three stays legal, because 923 existing findings
    carry none.

    The profiles are every one `readiness.profile_names` resolves: the packs under
    `templates/audit-profiles/` and the default `project` profile `reference-audit.md` declares,
    so the filer and `readiness.py profile` agree on which lenses exist.
    """
    lens = prose_value(fields, "lens")
    profile = prose_value(fields, "profile")
    run = prose_value(fields, "audit_run")
    if not (lens or profile or run):
        return fields
    import readiness  # noqa: PLC0415 - local: the filer reads the packs, it does not own them
    skill_dir = _audit_packs_skill_dir()
    packs = readiness.profile_names(skill_dir)
    # A profile no pack declares is refused FIRST and by name, listing what the resolver does
    # declare. It used to fall through to the "lens required" branch, which named `--audit-run` -
    # a flag the operator had not supplied - and named neither the profile nor the packs.
    if profile and profile not in packs:
        raise ValueError(
            f"no pack declares the profile {profile!r} - refusing to stamp a finding against a "
            f"pack that resolves to nothing. Profiles that exist: {', '.join(packs)}")
    if not lens:
        raise ValueError(
            "--lens is required alongside --audit-run or --profile: a class is counted PER LENS "
            "per run, so a finding stamped without one can never take part in the comparison the "
            "stamp exists for. Supply lens and run together, or neither")
    if not run:
        raise ValueError(
            "--audit-run is required alongside --lens: a lens seen once is the lens working and a "
            "lens seen across two runs is a detector owed, so the run is what makes the count "
            "mean anything. Supply both, or neither")
    owners = []
    unreadable = []
    for p in packs:
        # Guarded PER PACK. `resolve_profile` raises for a pack that parses to no lens, and
        # `reference-audit.md#audit-extend` invites a project to add packs - so a half-written one
        # is an expected state. Unguarded, an unrelated stub refused every attributed filing in the
        # project and named a file the operator had never mentioned. Same shape as
        # `readiness.cmd_validate_profiles`, forty lines away.
        # The reference profile reads its section from the skill directory's
        # `reference-audit.md`; a directory where that file is missing or not UTF-8 cannot
        # resolve it, which is the same unreadable state as a stub pack, not a crash.
        try:
            lenses = readiness.resolve_profile(p, skill_dir)["lenses"]
        except (readiness.UnknownProfile, OSError, UnicodeDecodeError):
            unreadable.append(p)
            continue
        if any(l["name"] == lens for l in lenses):
            owners.append(p)
    if not owners:
        detail = f". Profiles that could not be read: {', '.join(unreadable)}" if unreadable else ""
        raise ValueError(
            f"no profile or pack declares the lens {lens!r} - refusing to stamp a finding with a "
            f"lens that resolves to nothing. Profiles that exist: {', '.join(packs)}{detail}")
    if len(owners) > 1:
        # AMBIGUOUS, so refused rather than resolved alphabetically. Picking `owners[0]` made
        # supplying `--profile` and omitting it produce DIFFERENT records for the same finding,
        # from the very check that claims to be stronger than requiring all three.
        raise ValueError(
            f"the lens {lens!r} is declared by more than one pack or profile "
            f"({', '.join(owners)}), so the profile cannot be derived and the two would disagree "
            f"with a supplied one. Rename the lens in one pack so it identifies a single one")
    if profile and profile not in owners:
        raise ValueError(
            f"the lens {lens!r} belongs to {', '.join(owners)}, not to {profile!r} - a consistent-"
            f"looking pair naming the wrong pack is exactly what a per-field existence check "
            f"cannot see. Omit --profile and it is derived")
    import audit_cost  # noqa: PLC0415 - local: the filer reads the register, it does not own it
    reg = audit_cost.register(repo_root)
    if run not in reg["runs"]:
        # The hint depends on WHICH of the three states the register is in. Telling an operator to
        # record the run again when the register is merely CORRUPT appends a duplicate row to an
        # already-broken file, and the run they are being told to record is very likely in there.
        if reg["state"] == "corrupt":
            hint = (f"The register is UNREADABLE, so this run may well be recorded: {reg['detail']}"
                    f". Repair the shard by hand - do NOT re-record, which would append a "
                    f"duplicate to a file that is already broken")
        elif reg["state"] == "empty":
            hint = ("The register is empty - record the run with `audit_cost.py record --run-id` "
                    "first")
        else:
            hint = "Registered: " + ", ".join(sorted(reg["runs"]))
        raise ValueError(
            f"no audit run {run!r} in the register ({audit_cost.EVIDENCE}/"
            f"{audit_cost.LEDGER_PREFIX}-*.jsonl) - refusing to stamp a finding with a run nobody "
            f"recorded, because a one-character typo would otherwise manufacture a second "
            f"distinct run id and with it a false detector-owed verdict. {hint}")
    return {**fields, "lens": lens, "profile": profile or owners[0], "audit_run": run}


def _size_line(f: dict) -> str:
    """The `Size` metadata line: the T-shirt size (S/M/L/XL) a CR/RFC carries in place of points.
    Canonicalised through `sdlc_md.check_size` (a `--size m` becomes `M`) and written only when
    declared - a preview render for the grooming gate leaves it absent so the gate can see it is
    missing, exactly as `_affects_line` does."""
    val = str(f.get("size") or "").strip()
    return f"> **Size:** {sdlc_md.check_size(val)}\n" if val else ""


def _decision_question(title: str, options) -> str:
    """The D1 decision row, written from the finding's own options.

    The generator used to emit one fixed sentence - `Act on this finding or keep status quo`
    - into every RFC it filed, while the real options sat two lines above it in Design
    Options. A row that says nothing gets closed by nobody, so accepted RFCs accumulated an
    unanswered decision each; the accept gate now refuses that, which makes the generator
    that manufactures it the thing to fix.

    With two or more options the row states the choice between them. With one, or none, it
    poses the finding's own subject rather than a generic question - a finding always has a
    subject, so there is never a reason to fall back to boilerplate.
    """
    named = [str(o).strip() for o in (options or []) if str(o).strip()]
    subject = (title or "").strip().rstrip(".?") or "this finding"
    if len(named) >= 2:
        return f"Choose between: {', '.join(named[:-1])} or {named[-1]}"
    if len(named) == 1:
        return f"Whether to {named[0]}"
    return f"Whether to {subject[0].lower() + subject[1:] if subject else subject}"


#: Prose fields a caller can supply, and the section each is rendered under. Every filer must
#: LAND every one of these somewhere, or refuse: a field accepted at the CLI and dropped by the
#: renderer is content the author believes they filed. `artifact.py` was fixed for this class;
#: this renderer still had no home for a CR's `steps` or `fix`, so both were discarded in
#: silence - which is how the remedy of a change request about wasted time was itself lost.
_LANDABLE = (
    ("steps", "Steps to Reproduce"),
    ("fix", "Proposed Fix"),
    ("impact", "Impact"),
    ("recommendation", "Recommendation"),
)


def _land_unhomed(body: str, f: dict) -> str:
    """Append a section for every supplied prose field this type's renderer has no home for.

    Appended rather than refused, because the content is the point and an author who supplied
    it is right to expect it. Inserted BEFORE the revision history so the document keeps its
    shape."""
    # A HEADING, at the start of a line - not the substring anywhere in the document. Reading
    # it loosely meant a finding whose prose merely MENTIONED `## Impact` was refused as
    # already-homed, with a message that was false and no remedy; this project files bugs
    # about its own renderers constantly, so that case is the normal one.
    headings = {ln.strip() for ln in body.splitlines() if ln.startswith("## ")}
    missing = [(key, heading) for key, heading in _LANDABLE
               if str(f.get(key) or "").strip() and f"## {heading}" not in headings]
    if not missing:
        return body
    # ESCAPED, exactly as `_render_sections` escapes the fields it homes. This landed the raw
    # value while the renderers next to it apply `_prose_safe`, so a CR whose `steps` contained
    # a metadata-shaped line (`> **Points:** 99`) had it read back by `extract_field` as a real
    # declaration - the injection `_prose_safe` exists to stop, through the one path that
    # skipped it.
    extra = "".join(f"## {heading}\n\n{_field_safe(key, str(f[key]))}\n\n"
                    for key, heading in missing)
    marker = "## Revision History"
    return body.replace(marker, extra + marker, 1) if marker in body else body + "\n" + extra


def _refuse_dropped(body: str, f: dict) -> None:
    """Backstop: raise if any supplied prose field still reaches nothing.

    The lander above should make this unreachable. It exists because "the renderer covers every
    field" is exactly the belief that was false, and a filer that silently drops content is
    worse than one that stops."""
    lost = [key for key, _h in _LANDABLE
            if str(f.get(key) or "").strip() and _probe(f[key]) not in _probe(body)]
    if lost:
        raise ValueError(
            f"refusing to file: the supplied field(s) {', '.join(lost)} reach no section of "
            f"this document, so filing would discard content the author supplied")


def _probe(value) -> str:
    """Alphanumerics only - compares CONTENT across any escaping the renderer applied."""
    return "".join(c for c in str(value).lower() if c.isalnum())


def _render(type_: str, disp_id: str, title: str, today: str, f: dict,
            status: str | None = None) -> str:
    """A structured artifact body (required sections populated). `status` overrides the
    per-type create status (schema v3 files findings into `inbox`); None keeps the default."""
    body = _render_sections(type_, disp_id, title, today, f, status)
    body = _land_unhomed(body, f)
    _refuse_dropped(body, f)
    # Last, over the WHOLE body: a fenced block can only be recognised across the lines that
    # open and close it, which no per-field normaliser sees. Without it the filer mints
    # artefacts markdownlint MD040 refuses.
    return sdlc_md.normalise_fence_languages(body)


#: A CR's criteria section when none were supplied: a statement, not a `{{slot}}`, so the CR
#: validates at every status the shipped tools move it to. `artifact.py` writes the same line.
NO_CR_CRITERIA = "_None yet: add them here, or on the stories `refine` decomposes this into._"


def _render_sections(type_: str, disp_id: str, title: str, today: str, f: dict,
                     status: str | None = None) -> str:
    """The per-type layout. `_render` is the only caller; it lands anything this misses.

    The title is markdown-safed (`_md_safe`) for the H1, so an underscored identifier in it is not
    read as emphasis (MD037). The index row takes its title from this H1: the filer's append runs
    `reconcile.apply_type`, whose field projection writes the file's title into the row."""
    title = _md_safe(title)
    f = {**f, **{k: _field_safe(k, f[k]) for k in ("summary", "steps", "fix", "recommendation", "impact")
                 if isinstance(f.get(k), str)}}
    if isinstance(f.get("acs"), list):
        f = {**f, "acs": [_md_safe(a) for a in f["acs"]]}
    if isinstance(f.get("options"), list):
        f = {**f, "options": [_md_safe(o) for o in f["options"]]}
    if type_ == "bug":
        # Points are the job SIZE of the fix (Severity is its urgency - a different axis, and the
        # one a bug has always carried). Demanded, not optional: the sprint plan refuses a unit
        # nobody sized, so a bug filed without one is work that cannot be planned. It sizes the
        # unit in the plan instead of the planner falling back to a flat floor.
        points = f"> **Points:** {f['points']}\n" if f.get("points") is not None else ""
        return (f"# {disp_id}: {title}\n\n"
                f"> **Status:** {status or 'Open'}\n"f"> **Severity:** {normalise_severity(f['severity'])}\n"
                f"{points}{_affects_line(f)}{origin_line(f)}{escape_lines(f)}{_evidence_line(f)}{_mutation_link_lines(f)}{_audit_attribution_lines(f)}{_detector_for_lens_line(f)}"
                f"{_distinct_from_line(f)}"
                f"> **Created:** {today}\n{_stamp(f)}\n"
                f"## Summary\n\n{f['summary']}\n\n"
                f"{reach_section(f)}"
                f"## Steps to Reproduce\n\n{f['steps']}\n\n"
                f"## Proposed Fix\n\n{f['fix']}\n\n{root_cause_section(f)}"
                # Derived from the evidence above, so the lane that picks this up has a contract
                # and the engagement floor has something to read. Thin evidence is STATED here,
                # never scaffolded - see `criteria_block`.
                f"## Acceptance Criteria\n\n{_md_safe_criteria(criteria_block(type_, f))}\n\n"
                f"## Revision History\n\n| Date | Author | Change |\n| --- | --- | --- |\n"
                f"{rev_row(today, f, 'Filed')}\n")
    if type_ == "cr":
        # normalise: an AC supplied with its own leading checkbox ('- [ ] x',
        # '-[x] y') is not doubled into '- [ ] - [ ] x'
        stripped = [re.sub(r"^\s*-\s*\[[ xX]\]\s*", "", a) for a in f.get("acs") or []]
        verifiers = f.get("verify") or []
        acs = checklist_block(stripped, [verifiers] if isinstance(verifiers, str) else verifiers)
        acs = acs or NO_CR_CRITERIA
        impact = f"## Impact\n\n{f['impact']}\n\n" if f.get("impact") else ""
        return (f"# {disp_id}: {title}\n\n"
                f"> **Status:** {status or 'Proposed'}\n> **Priority:** {f['priority']}\n"
                f"> **Type:** {f.get('ctype') or 'Feature'}\n"
                f"{_size_line(f)}{_affects_line(f)}{_evidence_line(f)}"
                f"{_mutation_link_lines(f)}{_audit_attribution_lines(f)}{_detector_for_lens_line(f)}"
                f"{_distinct_from_line(f)}"
                f"> **Date:** {today}\n{_stamp(f)}\n"
                f"## Summary\n\n{f['summary']}\n\n"
                f"{impact}"
                f"## Acceptance Criteria\n\n{acs}\n\n"
                f"## Revision History\n\n| Date | Author | Change |\n| --- | --- | --- |\n"
                f"{rev_row(today, f, 'Raised')}\n")
    options = "\n".join(f"- **{o}**" for o in f["options"])
    decision = _decision_question(title, f["options"])
    return (f"# {disp_id}: {title}\n\n"
            f"> **Status:** {status or 'Draft'}\n{_size_line(f)}{_affects_line(f)}{_evidence_line(f)}"
            f"{_mutation_link_lines(f)}{_audit_attribution_lines(f)}{_detector_for_lens_line(f)}"
            f"{_distinct_from_line(f)}"
            f"> **Date:** {today}\n{_stamp(f)}\n"
            f"## Summary\n\n{f['summary']}\n\n"
            f"## Design Options\n\n{options}\n\n"
            f"## Recommendation\n\n{f.get('recommendation', 'TBD - pending decision.')}\n\n"
            f"## Open Decisions\n\n| # | Decision | Status |\n| --- | --- | --- |\n"
            f"| D1 | {decision} | Open |\n\n"
            f"## Revision History\n\n| Date | Author | Change |\n| --- | --- | --- |\n"
            f"{rev_row(today, f, 'Filed')}\n")


def append_index_row(repo_root: Path | str, type_: str, row_line: str) -> bool:
    """Insert a pre-built data-table row into a type's `_index.md` and recompute its summary
    counts (reusing reconcile). Locates the DATA table by its ID-column header, with the
    project's declared status-column aliases, so the row never lands in the Summary table or a
    later table the aliases do not name. Returns False if the index is absent or has no data
    table. The one row appender: the finding filer, `artifact new` and `artifact new_batch`
    all file through it."""
    root = Path(repo_root)
    index_path = root / sdlc_md.ARTIFACT_TYPES[type_][0] / "_index.md"
    if not index_path.exists():
        return False
    lines = index_path.read_text(encoding="utf-8").splitlines()
    hdr = sdlc_md.find_data_header(lines, conventions.status_aliases(root))
    if hdr is None:
        return False
    data_header = hdr[0]
    # Bound the scan to THIS table's contiguous rows (header, separator, then rows until the
    # first non-table line). Scanning to EOF let a later link-first view/breakdown table
    # capture the appended row, so it escaped the master table.
    end = data_header + 2  # past header + separator
    while end < len(lines) and lines[end].lstrip().startswith("|"):
        end += 1
    rows_after = [j for j in range(data_header + 2, end)
                  if lines[j].strip().startswith("| [")]
    pos = (max(rows_after) + 1) if rows_after else data_header + 2
    lines.insert(pos, row_line)
    sdlc_md.atomic_write(index_path, "\n".join(lines) + "\n")
    reconcile.apply_type(type_, root)  # recompute summary counts (tested)
    return True


def duplicate_candidates(repo_root: Path | str, title: str, fields: dict,
                         type_: str | None = None) -> list[dict]:
    """Existing artefacts a NEW finding would probably duplicate. The cheapest triage lens - a
    duplicate is cheapest to catch at filing, where the author has the most context. It reports the
    candidates and refuses nothing itself: a genuine near-miss is common and only the author can
    tell them apart, so the library filer warns, and only `refuse_duplicate`, which the filing CLI
    runs, refuses the strongest case unless the filer rules on it.

    ONE detector, shared with `artifact.py new`: both entry points call
    `artifact.duplicate_candidates`, so "is this a duplicate?" cannot be answered two ways. This
    used to carry a SECOND implementation - a Jaccard scorer over the open backlog - that disagreed
    with the mint-time one on real data (the pair that motivated the check scored 0.21 by Jaccard,
    under the bar, and 0.44 by the containment scorer that survives). Keeping two in sync is exactly
    what failed here, so the second is deleted rather than re-synced.

    `type_` scopes the comparison to ONE artefact type, matching `artifact new <type>` exactly, so
    the two entry points agree on SCOPE as well as algorithm - a bug is compared to bugs, not to
    CRs (comparing across types is the structural-pairing noise the within-type check avoids). When
    `type_` is None every dup-type is scanned (the type-agnostic caller). Terminal artefacts are in
    scope either way - re-filing a fixed bug is the costliest miss."""
    try:
        import artifact  # noqa: PLC0415 - deferred: artifact imports file_finding, so this is lazy
        root = Path(repo_root)
        types = (type_,) if type_ else artifact.DUP_TYPES
        out: list[dict] = []
        for t in types:
            out.extend(artifact.duplicate_candidates(root, t, title, fields))
        return sorted(out, key=lambda c: (-c["similarity"], c["id"]))
    except Exception as exc:  # noqa: BLE001 - a duplicate warning must never fail a filing
        sdlc_md.debug("file_finding.duplicate_candidates", exc)
        return []


def _ids_named(value: str) -> list[str]:
    """The ids a `distinct_from` value names: comma- or space-separated, in the order given."""
    return [tok for tok in re.split(r"[,\s]+", value or "") if tok]


def resolve_distinct_from(root: Path, fields: dict) -> dict:
    """`fields` with `distinct_from` canonicalised, or raise `ValueError` naming an id that
    resolves to no artefact. Each id the filer ruled on must be an artefact on disk, and is
    recorded as its file names it, so a ruling never points at nothing and no supplied text
    reaches the metadata line."""
    raw = prose_value(fields, "distinct_from")
    if not raw:
        return fields
    ids: list[str] = []
    for tok in _ids_named(raw):
        found = sdlc_md.find_by_id(root, tok)
        if not found:
            raise ValueError(f"--distinct-from {tok} names no artefact on disk: name the existing "
                             f"artefact this finding was ruled distinct from, as the refusal "
                             f"named it")
        cid = sdlc_md.extract_record_id(found[0].stem) or tok
        if cid not in ids:
            ids.append(cid)
    return {**fields, "distinct_from": ", ".join(ids)}


def refuse_duplicate(root: Path, type_: str, title: str, fields: dict) -> list[dict]:
    """Raise `artifact.DuplicateRefused` when the finding duplicates an artefact of its type that
    the filer has not ruled on; otherwise return the candidates it read.

    A duplicate here is the lens's strongest case: a candidate `artifact.duplicate_candidates`
    returns, so it scored at or above the lens's own bar, that shares EVERY path the filer
    declared in `affects`. Judged on the declared paths, before `complete_affects` folds a
    companion test in, so the test the tool adds cannot turn a full overlap into a partial one.
    A finding declaring no path, or sharing only some, is never refused: it keeps the warning.
    An id in `distinct_from` answers the candidate it names and no other. The filing CLI runs
    this before an id is minted; the library filer does not, since a machine caller has no filer
    present to rule."""
    candidates = duplicate_candidates(root, title, fields, type_=type_)
    import backlog_triage as bt  # noqa: PLC0415 - the lens's own path key, as artifact uses it
    declared = {k for k in (bt._affect_key(root, x)
                            for x in declared_affects(fields.get("affects"))) if k}
    ruled = {sdlc_md.norm_id(x) for x in _ids_named(prose_value(fields, "distinct_from"))}
    unanswered = [c for c in candidates
                  if declared and declared <= set(c["shared"])
                  and sdlc_md.norm_id(c["id"]) not in ruled]
    if not unanswered:
        return candidates
    import artifact  # noqa: PLC0415 - deferred: artifact imports file_finding
    named = "; ".join(
        f"{c['id']} [{c['status']}]: it shares every declared Affects path "
        f"({', '.join(c['shared'])}) and the duplicate lens scores the titles "
        f"{c['similarity']:.2f}, at or above its bar of {artifact.DUP_SHARED_AFFECTS_SIM}"
        for c in unanswered)
    ids = ",".join(c["id"] for c in unanswered)
    raise artifact.DuplicateRefused(
        f"this {type_} duplicates {named} - read it before filing again. If this is a different "
        f"finding, file it with --distinct-from {ids} to record that ruling on it")


def file_finding(repo_root: Path | str, type_: str, title: str, fields: dict,
                 dry_run: bool = False, counted: bool = True,
                 refuse_duplicates: bool = False) -> dict:
    """Allocate an ID, write a structured artifact, append its index row, recompute
    counts. Returns {id, path}, plus `duplicate_warnings` naming any artefact the finding
    overlaps. Raises ValueError on a missing required field.

    `refuse_duplicates=True` runs `refuse_duplicate` before an id is minted, as the filing CLI
    does; left False, as every machine caller leaves it, a duplicate is a warning only. A
    `distinct_from` field is resolved either way and recorded as the `Distinct-from` line.

    `counted=False` files outside the triage session cap: neither refused by it nor counted
    against it. For a record of a review outcome (a carry at the review cap), not a new finding.

    A bug always carries a `## Reach` section and an `(invariant)` first criterion: a missing
    one is derived from the finding (`derive_reach`), and the filing command warns that it was.
    A reach of the wrong type is refused before an id is reserved."""
    if type_ not in TYPES:
        raise ValueError(f"unknown type {type_!r} (expected bug|cr|rfc)")
    spec = TYPES[type_]
    missing = [k for k in spec["required"] if not fields.get(k)]
    if missing:
        raise ValueError(f"{type_} finding missing required field(s): {', '.join(missing)} "
                         "- the filer refuses to write a hollow artifact")
    if type_ == "bug":
        reach_paths(fields.get("reach"))          # a reach of the wrong type is refused, not coerced
        fields = derive_reach(title, fields)
        fields = resolve_origin(fields, title)   # refused if unknown, derived if absent
    # A criterion object is read as its text and verifier before anything is allocated.
    fields = criteria_objects(fields)
    # Refuse a field that would break out of its metadata line, index cell or bullet before
    # anything is allocated or written - the same guard the general creator runs, from the
    # same authority, so neither path is an escape hatch for the other.
    sdlc_md.check_creator_fields({**fields, "title": title})
    # `Evidence` is written into a metadata line of its own, so it is held to the same
    # one-line rule as every other metadata field rather than being the one that can break out.
    if isinstance(fields.get("evidence"), str):
        sdlc_md.require_single_line("evidence", fields["evidence"])
    # ... and refuse a CR/bug criterion carrying a command-shaped `Verify:` - a check nobody runs.
    check_prose_acs(type_, fields)
    root = Path(repo_root)
    today = fields.get("date") or date.today().isoformat()
    fields = {**fields, "date": today}
    # ... and refuse a declared `Affects` that resolves to nothing, before an id is allocated,
    # from the ONE seam every writer shares - naming the closest basename match where there is one.
    check_affects_resolvable(root, fields.get("affects"), type_)
    # ... and an escape whose release or unit does not resolve, by the rule `artifact new` runs.
    fields = check_escape(root, type_, fields)
    # ... and a ruling naming an artefact that does not exist; then, for the CLI, a duplicate the
    # filer has not ruled on, judged on the paths as declared, before any companion is folded in.
    fields = resolve_distinct_from(root, fields)
    declared_candidates = (refuse_duplicate(root, type_, title, fields)
                           if refuse_duplicates else None)
    # ... and refuse a `Verify:` selector that names no test that exists, from the same seam and
    # for the same reason: writing a reference before establishing its referent is an ordering
    # mistake a machine can catch and a human reliably will not.
    for _expr, _why in check_verify_selectors(root, fields):
        if _why:   # empty = the normal ordering; noting it would fire on every story
            print(f"note: `Verify:` selector not judged here ({_why}): {_expr}",
                  file=sys.stderr)
    # ... and COMPLETE an understated one: a source file declared without its existing test is a
    # footprint smaller than the change, and the tool holds the exact path at the moment it would
    # otherwise only complain about it. Written, then reported - never silently.
    completed, added = complete_affects(root, fields.get("affects"), type_)
    if added:
        fields = {**fields, "affects": completed}
        report_completed_affects(added)
    # ... and refuse an attribution to a mutation run the series does not hold, before an id is
    # allocated: a finding stamped with an unresolvable run claims a provenance nobody can check.
    fields = check_mutation_run(root, fields)
    # PRE-MINT, beside the mutation guard: before the advisory lock and before an id is
    # allocated, so a refused attribution costs no id.
    fields = check_audit_attribution(root, fields)
    # ... and refuse an artefact the PLANNER would then refuse to plan: the body about to be
    # written is judged by `sprint.breakdown` itself. A preview id is enough - the grooming
    # fields the gate reads are in the metadata block, which does not depend on the id.
    # BEFORE the id is minted, alongside the grooming check that already guards this point.
    # REPORTED here, REFUSED at `sprint plan`: filing captures a finding, planning commits to
    # one, and refusing at the filer breaks capture across every consuming project's scripts.
    _unverifiable = report_unverifiable_criteria(fields, type_)
    if _unverifiable:
        print(_unverifiable, file=sys.stderr)
    check_groomed(root, type_, _render(type_, "PREVIEW", title, today, fields))
    # Parent link (spawning a child under an RFC/CR): the parent must RESOLVE before
    # anything is minted - a child born pointing at nothing is the asymmetry class the
    # bidirectional wiring exists to abolish.
    parent = prose_value(fields, "parent")
    parent_path = parent_type = None
    if parent:
        found = sdlc_md.find_by_id(root, parent)
        if not found:
            raise ValueError(f"--parent {parent} does not resolve to any artefact - "
                             f"a child is never minted against a missing parent")
        parent_path, parent_type = found
        # RESOLVING is not the same as being able to CARRY a child, and BG0619 made the two
        # diverge: widening `find_by_id` to reach retros, handoffs and reviews meant a
        # `--parent RETRO0109` sailed through the guard above, the child was minted AND indexed
        # AND stamped with a one-way `> **Parent:**` line, and only then did `write_decomposed`
        # raise on the meta artefact's absent Status line. The command exited 1 saying "file
        # refused" over a child that exists on disk - which is the exact asymmetry the guard
        # was written to abolish, reintroduced one layer further in. So the guard now asks the
        # question the write will ask: can this parent hold the link?
        if not sdlc_md.extract_field(
                sdlc_md.read_text_safe(parent_path), "Status"):
            raise ValueError(
                f"--parent {parent} resolves to {parent_path.name}, which carries no "
                f"`> **Status:**` line to anchor a child link after - so the back-link cannot "
                f"be written and the child would point one way at a parent that does not point "
                f"back. A retro, handoff or review records what happened; it does not decompose "
                f"into work. File against the RFC, CR, epic or story the work belongs to.")
        parent = sdlc_md.norm_id(parent)
    # The cheapest triage lens, run BEFORE the id is minted: does this finding overlap an artefact
    # already filed? A warning attached to the result; the CLI's refusal ran above. The scan
    # reads every artefact of the type, so the refusal's own scan is reused while the Affects
    # it judged is still the Affects here, and run again only once a companion was folded in.
    warnings = (declared_candidates if declared_candidates is not None and not added
                else duplicate_candidates(root, title, fields, type_=type_))
    if dry_run:
        result = _file_finding_locked(root, type_, spec, title, fields, today, dry_run=True)
    else:
        # CR0183/BG0076: allocate id + write file + append row under the advisory cross-process
        # lock, so concurrent filers (multi-agent waves) cannot mint the same v2 id or clobber a
        # shared index row. Best-effort - a no-op on non-POSIX, exactly like `artifact new`.
        with sdlc_md.allocation_lock(root):
            result = _file_finding_locked(root, type_, spec, title, fields, today, dry_run=False,
                                          counted=counted)
            if parent_path is not None and result.get("path"):
                # wire BOTH directions inside the same lock as the mint, so two
                # concurrent same-parent spawns cannot lose an update on the
                # parent's Decomposed-into read-modify-write
                sdlc_md.insert_after_status(Path(result["path"]), f"> **Parent:** {parent}")
                existing = sdlc_md.decomposed_ids(parent_path.read_text(encoding="utf-8"))
                child_id = sdlc_md.norm_id(result["id"])
                if child_id not in existing:
                    sdlc_md.write_decomposed(parent_path, [*existing, child_id])
                # the parent's index row projects that line: bring its spawned-work cell, and
                # that one row, up to date now so the next commit finds no drift
                _sync_parent_cell(root, parent_type, parent)
    if warnings:
        result["duplicate_warnings"] = warnings
    return result


def _sync_parent_cell(root: Path, parent_type: str, parent_id: str) -> None:
    """Write the spawned-work cell of the parent's own index row from the census, as
    `reconcile.apply_spawned_column` writes it, and touch no other row. That apply reads every
    row of every request index, one census scan each, while the caller holds the allocation lock;
    this scans the corpus once, for the one parent. A cell naming work the census cannot see is
    left as it is (the safe direction, as there), and so is a cell that already agrees."""
    index = Path(root) / sdlc_md.ARTIFACT_TYPES[parent_type][0] / "_index.md"
    if not index.is_file():
        return
    text = sdlc_md.read_text_safe(index)
    lines = text.splitlines(True)
    want = sdlc_md.norm_id(parent_id)
    actual: set[str] | None = None
    for line_no, cells, col, rid in reconcile._spawned_column_rows(text):  # noqa: SLF001
        if rid != want:
            continue
        if actual is None:
            actual = {sdlc_md.norm_id(cid) for cid, _t in sdlc_md.children_of(root, parent_id)}
        claimed = {sdlc_md.norm_id(x) for x in sdlc_md.ID_SEARCH_RE.findall(cells[col] or "")}
        if claimed == actual or claimed - actual:
            continue
        line = lines[line_no]
        row = reconcile._split_row_cells(line)  # noqa: SLF001
        if col >= len(row):
            continue
        row[col] = ", ".join(sorted(actual)) or "--"
        lines[line_no] = "| " + " | ".join(row) + " |" + ("\n" if line.endswith("\n") else "")
        sdlc_md.atomic_write(index, "".join(lines))
        return


#: What a schema v3 preview shows in place of an id; `artifact.py` shows the same wording (it imports
#: this module, so the constants live on the side that cannot import it back).
V3_PREVIEW_ID = "<minted-at-write>"
V3_PREVIEW_NOTE = ("note: ids are minted at write time on a schema v3 project; the id above "
                   "is a placeholder, not the id the real run will create")


def _file_finding_locked(root: Path, type_: str, spec: dict, title: str, fields: dict,
                         today: str, dry_run: bool, counted: bool = True) -> dict:
    v3_preview = dry_run and sdlc_md.is_schema_v3(root)
    if v3_preview:
        # A ULID is drawn afresh on the real run, so a preview of one is a promise nothing
        # keeps: show a placeholder, never a minted-looking id.
        file_id = disp_id = f"{sdlc_md.ARTIFACT_TYPES[type_][1]}-{V3_PREVIEW_ID}"
    elif sdlc_md.is_schema_v3(root):
        # era-aware: a v3 project's findings mint the same collision-checked ULID form as
        # `artifact new` - sequential numbers here would race and shadow live ULID aliases.
        file_id = disp_id = sdlc_md.mint_v3_id(root, type_)
    else:
        n = _next_number(root, type_)
        file_id = f"{spec['prefix']}{n:04d}"
        disp_id = spec["disp"].format(n=n)
    slug = _slug(title)
    rel_dir = sdlc_md.ARTIFACT_TYPES[type_][0]
    path = root / rel_dir / f"{file_id}-{slug}.md"
    if path.exists():
        raise FileExistsError(path)
    # schema v3: findings file into `inbox` (a different seat then triages them into the
    # workflow); dormant under v2, where the per-type create status is kept.
    create_status = (sdlc_md.INBOX_STATUS
                     if type_ in sdlc_md.FINDING_TYPES and sdlc_md.is_schema_v3(root)
                     else spec["status"])
    # Triage noise controls (v3 only, dormant on v2): a Low-severity finding folds into a
    # themed consolidation CR instead of minting its own artefact; the session cap refuses a
    # flood loudly. `severity` (bug) or `priority` (cr) carries the Low signal.
    sev = fields.get("severity") or fields.get("priority")
    if triage_noise.should_consolidate(root, sev):
        if dry_run:
            return {"id": None, "file_id": None, "path": None,
                    "consolidated": True, "dry_run": True}
        res = triage_noise.consolidate_low_finding(root, type_, title, fields, today)
        res.setdefault("indexed", True)
        return res
    if dry_run:  # preview: write nothing
        indexed = (root / rel_dir / "_index.md").exists()
        return {"id": disp_id, "file_id": file_id, "path": str(path),
                "indexed": indexed, "dry_run": True,
                **({"note": V3_PREVIEW_NOTE} if v3_preview else {})}
    if counted:
        triage_noise.enforce_session_cap(root)  # refuse the N+1th individual finding loudly (v3)
    raised_by = sdlc_md.authorship_value(fields.get("author"), root)
    # The index's Author column and the Revision History row both take the resolved author's
    # NAME (the typed triple is the `Raised-by` field's job), so an unattributed filing still
    # names whoever raised it - the invoking agent - rather than a literal or a blank cell.
    fields = {**fields, "_raised_by": raised_by, "author": sdlc_md.authorship_name(raised_by)}
    # WHERE a finding was raised (US0561). A caller filing for a run (the close) names the run
    # itself in `_batch`; otherwise the stamp names the run that is open, or states that none is,
    # and carries the MOMENT of filing:
    # `Created` is only a date, so a finding filed later on a report's own day could not be told
    # from one filed before it, and entered the report's re-derivation alone. The moment is the
    # stamp's last token, where `sprint_report` and `close_owed` look for it. The delivery-batch
    # span the stamp once named is retired: nothing opened one any more.
    fields = {**fields, "_batch": fields.get("_batch") or _raised_in_batch(root)}
    sdlc_md.atomic_write(path, _render(type_, disp_id, title, today, fields, create_status))
    if counted:
        triage_noise.record_creation(root)  # count this minted finding against the session budget
    # One shared header-driven row builder for both create paths: read the index's
    # own columns and fill by name, identical to `artifact new`.
    indexed = False
    idx = root / rel_dir / "_index.md"
    if idx.exists():
        hdr = sdlc_md.find_data_header(idx.read_text(encoding="utf-8").splitlines(),
                                         conventions.status_aliases(root))
        if hdr:
            link = f"[{disp_id}]({file_id}-{slug}.md)"
            row = sdlc_md.row_from_header(hdr[1], link, title, create_status, fields,
                                          status_aliases=conventions.status_aliases(root))
            indexed = append_index_row(root, type_, row)
    return {"id": disp_id, "file_id": file_id, "path": str(path), "indexed": indexed}


#: The types `file` mints, from `--type` or a document's `type` key.
FILE_TYPES: tuple[str, ...] = ("bug", "cr", "rfc")


def cmd_file(args: argparse.Namespace) -> int:
    flags = {"severity": args.severity, "priority": args.priority, "ctype": args.ctype,
             "summary": args.summary, "steps": args.steps, "fix": args.fix,
             "impact": args.impact, "points": args.points, "size": args.size,
             "affects": args.affects, "evidence": getattr(args, "evidence", None),
             "author": args.author, "recommendation": args.recommendation,
             "parent": getattr(args, "parent", None),
             "mutation_run": getattr(args, "mutation_run", None),
             "mutation_target": getattr(args, "mutation_target", None),
             # This dict is hand-enumerated, so a new argparse flag absent from it is parsed and
             # silently DROPPED - the filing then succeeds unattributed while every test that
             # calls `file_finding()` directly still passes.
             "lens": getattr(args, "lens", None),
             "profile": getattr(args, "profile", None),
             "audit_run": getattr(args, "audit_run", None),
             "detector_for_lens": getattr(args, "detector_for_lens", None),
             "escaped": getattr(args, "escaped", None) or None,
             "shipped_in": getattr(args, "shipped_in", None),
             "escaped_via": getattr(args, "escaped_via", None),
             "distinct_from": getattr(args, "distinct_from", None),
             "reach": getattr(args, "reach", None),
             "invariant": getattr(args, "invariant", None),
             "origin": getattr(args, "origin", None),
             "origin_source": getattr(args, "origin_source", None)}
    flags = {k: v for k, v in flags.items() if v is not None}
    if args.ac:
        flags["acs"] = args.ac
    if getattr(args, "verify", None):
        flags["verify"] = args.verify
    if args.option:
        flags["options"] = args.option
    if args.title:
        flags["title"] = args.title
    # The values that DID cross a shell, and only those: a `$(` that arrived intact through the
    # file is data, and warning about it would train the reader to ignore the warning.
    if refuse_completed_substitution(flags, "file"):
        return 1
    report_shell_hazards(flags)
    try:
        # `type` stands in for the `--type` flag, so the document can be the whole invocation.
        from_file = (load_fields_file(args.fields_file, (*FIELDS_FILE_KEYS, "type"))
                     if args.fields_file else {})
        # The prose resolution that follows the loader. This command reads the document itself
        # rather than through `resolve_prose_fields` - it carries typed keys the shared resolver's
        # callers do not - so the rule is applied here by its own call, over the free-text half of
        # the filer's key set. Without this line the loader accepts `"impact": false` and the
        # field is silently dropped by the very guard that was supposed to read it.
        _refuse_non_string_prose(args.fields_file, from_file, FIELDS_FILE_PROSE_KEYS)
    except ValueError as exc:
        print(f"file refused: {exc}", file=sys.stderr)
        return 1
    type_ = args.type or from_file.pop("type", None)
    if type_ not in FILE_TYPES:
        print(f"file_finding.py file: error: --type must be one of {', '.join(FILE_TYPES)} "
              f"(got {type_!r}) - pass --type, or a \"type\" key in the --fields-file document",
              file=sys.stderr)
        return 2
    from_file.pop("type", None)              # an explicit --type wins over the document
    fields = {**from_file, **flags}          # an explicit flag wins over the document
    try:
        check_verify_pairing(fields)
        refuse_bug_only_fields(type_, fields)  # a CR's reach or origin is refused, not dropped
    except ValueError as exc:
        print(f"file refused: {exc}", file=sys.stderr)
        return 1
    title = fields.pop("title", None)
    if not title:
        print("file refused: no title - pass --title, or a \"title\" key in the "
              "--fields-file document", file=sys.stderr)
        return 1
    try:
        # A malformed reach, or a reach or invariant that is not real text, is refused here,
        # before an id is reserved, as is a missing one with no real text to derive it from; a
        # missing one is derived by `file_finding` and the filer is warned once it is written.
        gaps = missing_reach(fields) if type_ == "bug" else []
        if gaps:
            derive_reach(title, fields, strict=True)
        # An unknown origin, or one with no source, is refused here; a missing one is derived
        # by `file_finding` and the filer is warned once it is written, as for the reach.
        origin_derived = type_ == "bug" and not prose_value(fields, "origin")
        if type_ == "bug":
            resolve_origin(dict(fields), title)
        result = file_finding(args.root, type_, title, fields, dry_run=args.dry_run,
                              refuse_duplicates=True)
    except EscapeRefused as exc:
        print(f"file refused: {exc}", file=sys.stderr)
        return 2
    except (ValueError, FileExistsError) as exc:
        # a refusal is a message, not a traceback - the reason and the fix, on stderr
        # (exit 1: the same code the top-level guard has always given refusals)
        print(f"file refused: {exc}", file=sys.stderr)
        return 1
    warn_derived_reach(gaps)
    if type_ == "bug" and (why := bar_self_reference(
            prose_value(fields, "severity"), _verify_selectors(fields))):
        print(f"warning: {why}. `sprint.py plan` refuses it", file=sys.stderr)
    if origin_derived:
        warn_derived_origin()
    verb = "would file" if result.get("dry_run") else "filed"
    if args.format == "json":
        print(json.dumps(result, indent=2))
    else:
        print(f"{verb} {result['id']} -> {result['path']}")
        if result.get("note"):
            print(result["note"])
        for c in result.get("duplicate_warnings", []):
            print(f"  warning: possible duplicate of {c['id']} ({c['type']}): shares "
                  f"{', '.join(c['shared'])}, {int(c['similarity'] * 100)}% similar wording - "
                  f"merge or confirm they are distinct")
    return 0


def cmd_rebuild(args: argparse.Namespace) -> int:
    res = reconcile.apply_type(args.type, Path(args.root))
    print(f"rebuilt {args.type} index counts (counts_updated={res['counts_updated']})")
    return 0


#: The severities the release bar and the disclosure page between them recognise. A value
#: outside this set is in NEITHER, so both readers drop it and a finding absent from the
#: bar reads exactly like a corpus that is clean. Refused at the point of filing rather
#: than normalised: guessing what `major` meant would put a word nobody chose on the
#: record. Both writers of this field carry it - guarding one leaves the class open
#: through the other.
SEVERITY_VOCAB = ("Critical", "High", "Medium", "Low")


def normalise_severity(value: str | None) -> str:
    """The canonical spelling of a severity, or raise `ValueError` naming the accepted set.

    CASE-FOLDED, not case-sensitive. Both readers fold - `known_issues._matches` does, and its
    own docstring says the corpus holds seven bugs written `high` - so a writer that refuses
    them refuses 21 findings the release bar and the disclosure page classify perfectly well.
    Folding case is not guessing at intent, which is what refusing an unrecognised word is for;
    it is the same reading the readers already take.

    Raising rather than returning a default: a severity nobody recognises is dropped by BOTH
    readers, so it is absent from the release bar and the disclosure page at once, and absence
    reads exactly like a clean corpus.
    """
    raw = (value or "").strip()
    for known in SEVERITY_VOCAB:
        if raw.casefold() == known.casefold():
            return known
    raise ValueError(
        f"severity {raw!r} is not one of {', '.join(SEVERITY_VOCAB)}. A value outside that set "
        f"is dropped by the release bar AND the disclosure page, so the finding is absent from "
        f"both and the absence reads like a clean corpus.")

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Deterministic Bug/CR/RFC finding filer.")
    sub = p.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("file", help="File one structured artifact from a finding.")
    f.add_argument("--type", choices=FILE_TYPES,
                   help="required unless the --fields-file document carries a \"type\" key")
    f.add_argument("--fields-file", dest="fields_file", metavar="FINDING.json",
                   help="THE RECOMMENDED PATH. A JSON object of the same field names, read "
                        "straight off disk so no value ever crosses a shell. Use it for any "
                        "finding whose prose contains commands - backticks and `$(` are command "
                        "substitution inside a shell argument, so on the flag path the steps are "
                        "EXECUTED rather than stored (a filing once ran `git commit -a` against "
                        "the live repository). A file is also re-runnable, committable as "
                        "evidence and diffable. An explicit flag overrides the document")
    f.add_argument("--title", help="required unless the --fields-file document carries a title")
    f.add_argument("--summary")
    f.add_argument("--severity",
               help="bug severity - Critical, High, Medium or Low. A value outside that set is REFUSED rather than normalised: guessing what `major` meant would put a word nobody chose on the record, and a severity in neither the barred nor the disclosed set is dropped by the release bar and the disclosure page alike, silently")
    f.add_argument("--priority", help="cr/rfc priority")
    f.add_argument("--ctype", help="cr type (Improvement/Feature/Bug)")
    f.add_argument("--steps", help="bug steps to reproduce, written as given: fence a command so markdown renders it as code")
    f.add_argument("--fix", help="bug proposed fix")
    f.add_argument("--reach", action="append", metavar="PATH",
                   help="bug: a code path or entry point the defect reaches (repeatable; "
                        "every path, not only the one reproduced; derived with a warning when "
                        "omitted)")
    f.add_argument("--invariant",
                   help="bug: the rule the bug's Impact states, worded to hold over every path "
                        "in the reach; written as the bug's first criterion, AC1 (invariant)")
    f.add_argument("--origin",
                   help="bug: where the defect came from - regression, gap or pre-existing; "
                        "anything else is refused, and an omitted one is derived with a warning")
    f.add_argument("--origin-source", dest="origin_source",
                   help="bug: the unit the defect came from, or a rough date for pre-existing")
    f.add_argument("--impact", help="cr: who this affects and what breaks")
    # Deliberately NOT an argparse `choices` list: argparse would exit 2 with a bare "invalid
    # choice", and the whole point of refusing a 7 is to explain WHY the scale has no 7. The
    # value is checked by `sdlc_md.check_points` - the one definition both creators share.
    f.add_argument("--points",
                   help="job SIZE of a DELIVERY unit (a bug), on the modified Fibonacci scale "
                        f"({', '.join(str(p) for p in sdlc_md.POINTS_SCALE)}) - RELATIVE to "
                        "units already delivered, not a prediction of time. A bug's Severity is "
                        "its urgency, a different axis. Required for a bug: `sprint plan` refuses "
                        "a unit nobody sized. A value off the scale is refused, never rounded; "
                        "above 8, split the unit. A CR is a REQUEST - it takes --size, not --points.")
    # A CR/RFC is a container/request, sized coarsely BEFORE decomposition: a T-shirt Size, not
    # story points (which belong on the measured delivery unit). Not an argparse `choices` list,
    # for the same reason --points is not: a bare "invalid choice" teaches nothing, and the value
    # is checked by `sdlc_md.check_size` so the refusal can explain why a request is not pointed.
    f.add_argument("--size",
                   help="T-shirt size of a REQUEST/container (a cr, or optionally an rfc): "
                        f"{' | '.join(sdlc_md.SIZE_SCALE)}. Sized coarsely before the request is "
                        "decomposed into stories - a CR is not a unit of work until it is broken "
                        "down: optional at filing, as `refine` sizes the epic it writes, not the CR. "
                        "Story points belong on the delivery unit (a story/bug), not on the request.")
    f.add_argument("--affects",
                   help="comma-separated files the FIX will touch - where the change lands, not "
                        "where the evidence was read - written as the `Affects` metadata line. "
                        "Include the test file: a fix arrives with a test, so that test is part "
                        "of the footprint. Required for a bug: `sprint plan` refuses a "
                        "unit that names no files - it cannot size one, nor see two units "
                        "colliding on the same file. Optional on an rfc (not a sprint unit)")
    f.add_argument("--evidence",
                   help="WHERE this finding was observed - a review, a transcript, a log, a "
                        "file:line. Recorded as the `Evidence` metadata line and deliberately "
                        "kept OUT of `Affects`: the evidence site is not where the fix lands, and "
                        "a footprint naming it groups the unit by a surface no code will change")
    f.add_argument("--escaped", action="store_true", default=None,
                   help="bug: the defect escaped to production. Needs --shipped-in; writes "
                        "`Escaped: yes` and scaffolds a Root Cause section Fixed waits on")
    f.add_argument("--shipped-in", dest="shipped_in", metavar="RELEASE",
                   help="bug: the release the escaped defect shipped in - its git tag, with or "
                        "without the leading v, stored as the tag is spelt. A version with no "
                        "tag behind it is refused, since `escape.py trace` reads a release "
                        "from its tag")
    f.add_argument("--escaped-via", dest="escaped_via", metavar="UNIT",
                   help="bug: the story or bug that let the escape through; must be on disk. "
                        "Optional: `escape.py trace` proposes it from the release. The trace's "
                        "--confirm accepts only a unit the release shipped, so naming one no "
                        "commit of the release names prints a note")
    f.add_argument("--distinct-from", dest="distinct_from", metavar="ID[,ID]",
                   help="the existing artefact(s) of this type you ruled this finding distinct "
                        "from. Without it a finding sharing every declared Affects path with one "
                        "and scoring at or above the duplicate lens's bar is refused before an "
                        "id is minted; with it, recorded as the `Distinct-from` line. Each id "
                        "must resolve, and answers only the duplicate it names")
    f.add_argument("--ac", action="append", help="cr acceptance criterion (repeatable)")
    f.add_argument("--verify", action="append",
                   help="the executable check for the --ac in the SAME POSITION (repeatable, "
                        "paired positionally). Written verbatim - never markdown-safed, because "
                        "a backticked token in a selector is unrunnable and, under a shell verb, "
                        "is command substitution. An authored --ac with no --verify is REPORTED "
                        "here and REFUSED by `sprint plan`, which is where work is committed to")
    f.add_argument("--option", action="append", help="rfc design option (repeatable)")
    f.add_argument("--recommendation", help="rfc recommendation")
    f.add_argument("--parent", help="spawn this finding as a child of an existing RFC/CR: the parent must resolve, and BOTH link directions are wired at mint")
    f.add_argument("--mutation-run", dest="mutation_run", metavar="MRUNxxx",
                   help="the mutation run that raised this finding, as recorded in "
                        "sdlc-studio/.local/mutation-series.jsonl. The run's yield is counted "
                        "in artefacts filed against it, so a survivor only becomes yield here. "
                        "A run the series does not hold is refused, never stamped")
    f.add_argument("--mutation-target", dest="mutation_target",
                   help="the file the surviving mutant sat in (default: the run's own targets)")
    f.add_argument("--lens",
                   help="the audit lens that found this, as a pack declares it. Stamped as "
                        "`Audit-lens` so a class recurring across runs can be counted from a "
                        "field rather than a regex over prose. Requires --audit-run; a lens no "
                        "pack declares is refused before an id is minted")
    f.add_argument("--profile",
                   help="the lens pack --lens belongs to (default: DERIVED, since a lens name "
                        "resolves to exactly one pack). Supplied, a lens/profile mismatch is "
                        "refused - which is what an existence check per field cannot catch")
    f.add_argument("--detector-for-lens", dest="detector_for_lens",
                   help="this unit exists to BUILD the mechanical detector for that lens. Stamped "
                        "as `Detector-for-lens` and OUTSIDE the lens/run pair, because the unit "
                        "spans two runs and so has no single one; it is what makes "
                        "`detector-owed --file` idempotent on an exact field rather than a title")
    f.add_argument("--audit-run", dest="audit_run",
                   help="the audit run that raised this finding, as recorded in the audit-cost "
                        "ledger by `audit_cost.py record --run-id`. Requires --lens. A run the "
                        "register does not hold is refused, so a typo cannot manufacture a second "
                        "distinct run and with it a false detector-owed verdict")
    f.add_argument("--author",
                   help="authorship of record, stamped as `Raised-by`: 'Name; type; version' "
                        "(type is human|persona|agent) or a bare name; defaults to the "
                        "invoking agent (SDLC_AUTHOR when set)")
    f.add_argument("--root", default=".")
    f.add_argument("--dry-run", action="store_true", dest="dry_run", help="preview; write nothing")
    f.add_argument("--format", choices=("text", "json"), default="text")
    f.set_defaults(func=cmd_file)
    r = sub.add_parser("rebuild", help="Recompute a type's index summary counts.")
    r.add_argument("--type", required=True, choices=("bug", "cr", "rfc", "story", "epic"))
    r.add_argument("--root", default=".")
    r.set_defaults(func=cmd_rebuild)
    sdlc_md.add_global_root(p)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    # Resolve the root ONCE and write it back, so every verb below anchors on the tree the
    # run belongs to. The family default `.` means "work it out from here", not "the cwd
    # is the project": otherwise a run from a subdirectory acts on a stray tree and exits 0.
    args.root = str(sdlc_md.resolve_root(args))
    return args.func(args)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
    except Exception as exc:  # noqa: BLE001 - top-level guard
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(1)
