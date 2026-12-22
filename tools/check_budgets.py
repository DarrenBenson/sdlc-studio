#!/usr/bin/env python3
"""Enforce size budgets on the always-loaded files and line budgets on the reference files.

A skill-development CI tool (lives in tools/). The Agent Skills guidance
caps SKILL.md at 500 lines; reference files are progressively loaded but
past ~600 lines partial reads start missing content, so growth beyond
that needs deliberate sign-off here rather than accretion. AGENTS.md and
SKILL.md are loaded on every call, so they are also held by size, which is
what a call pays for, not lines (US1129).

Rules:
- SKILL.md must stay under 500 lines (hard).
- AGENTS.md at the root, when there is one, is at most 7,000 chars (hard).
- SKILL.md is at most 8,000 tokens, estimated at 2.73 chars a token, and its
  frontmatter description at most 600 chars (hard).
- Any reference-*.md over 600 lines must appear in ALLOWLIST (hard),
  recorded with its ceiling; an allowlisted file may not exceed its
  ceiling by more than 5% (hard) - shrink it or consciously raise the
  ceiling in this file.

Usage:
    python3 tools/check_budgets.py [--root DIR]

Exits non-zero on any violation.
"""
from __future__ import annotations

import argparse
import math
import re
import sys
from pathlib import Path

SKILL_DIR = ".claude/skills/sdlc-studio"
SKILL_MD_BUDGET = 500
#: AGENTS.md, in chars. It sits in the instructions of every agent here, main thread and
#: subagent alike, on every call; it was 15,786 chars when this budget was set (CR0677).
AGENTS_MD_BUDGET = 7000
#: SKILL.md's ceiling in ESTIMATED tokens: chars / CHARS_PER_TOKEN, rounded up. A line count
#: cannot see a page that grows by lengthening its lines.
SKILL_MD_TOKEN_BUDGET = 8000
#: The chars a token measured on AGENTS.md against a floor session (CR0677); an estimate, not a
#: tokenizer, so the ceiling above carries headroom over the file it was set against.
CHARS_PER_TOKEN = 2.73
#: The frontmatter `description`, in chars: it is listed in every session whether or not the
#: skill is invoked.
SKILL_DESCRIPTION_BUDGET = 600
REFERENCE_BUDGET = 600


CEILING_TOLERANCE = 1.05

# Files allowed over REFERENCE_BUDGET, with the line count recorded when
# they were allowlisted (v2.0.0). Raising a ceiling is a deliberate,
# reviewed act - do it here, with a reason in the commit message.
ALLOWLIST = {
    # Crossed the 600 un-allowlisted budget when US0658's generated Reading Guide landed:
    # both sat in the 620s already, and a guide is worth roughly 15 lines on a file an agent
    # would otherwise read whole. Allowlisted deliberately at their measured size rather than
    # splitting a reference to fit a generator, which would be the tail wagging the dog.
    "reference-consult.md": 634,
    "reference-prd.md": 660,
    # The evidence annex documents every committed record a consumer parses: the report of
    # record, its fingerprint, the run record, the lesson store, the evidence logs and the
    # ledgers. Each is a contract table a conformance test reads by heading, so splitting
    # the page would split the contract; held at its measured size, guide included.
    # +18 for the Review yield section's catalogue rows and its re-derivation clause (US1359).
    # +1 for the unmeasured_dollar_reach rule-mark row (BG1958, catalogued by BG1961).
    "reference-evidence-schema.md": 767,
    "reference-epic.md": 1102,
    "reference-story.md": 1091,
    "reference-code.md": 974,
    "reference-outputs.md": 869,  # +RFC0012 index-archival + slice-read conventions (CR0041)
    "reference-decisions.md": 812,
    "reference-test-best-practices.md": 788,  # +assertion-integrity + mutation-check section (CR0131)
    "reference-config.md": 698,  # +repair-plan gate keys (EP0106): a new opt-in config surface
                                 # Raised 695 -> 698 for US1165: the routing.effort key's YAML
                                 # line and two table rows, a new config surface documented
                                 # where its siblings are; the page was at its +5% tolerance.
    "reference-review.md": 819,  # +closing-review brief (EP0108/EP0109) +supersession boundary rule
                                 # first pass and the standing adversarial practices;
                                 # +the verdict-log supersession section (EP0133/US0374/US0375):
                                 # the correction path and what a retired row does to each gate.
                                 # Raised 705 -> 755 for US0504/US0505: where a delegated reviewer
                                 # mutates (isolated checkout, never the author's tree - a reviewer
                                 # reverted a shipped repair mutating a live one) and the standing
                                 # practice that a behaviour-changing repair carries a test. Both
                                 # are doctrine nothing executes, so the reference IS the artefact
    # 797: +the in-flight controls section (US0473). Raised DELIBERATELY, in the same commit
    # as the prose it admits, and set to the file's actual length rather than a round number
    # with headroom - a ceiling with slack in it is one that stops noticing growth.
    # Raised 855 -> 859 for US0823 (RUN-01M2JA6J): step 5c now states that an UNANSWERED batch
    # unit refuses the file-and-close exit, because a stop-ship question is answered and never
    # filed. That is hand-written doctrine for a delivered behaviour, not a generated guide -
    # the prose was tightened by four lines first, and the rule still costs four it cannot give
    # back. The pinned value in tools/tests/test_check_budgets.py moves with it, so a ceiling
    # raised to fit a GENERATOR is still refused.
    # Raised 859 -> 868 for US1051: the small-change path is written down once, in a section of
    # this page ({#small-change}), because the path's disqualifiers must be compared with the
    # set small_change.py publishes. Hand-written doctrine for a delivered behaviour, not a
    # generated guide, and kept to eight lines plus one guide row; the pinned value in
    # tools/tests/test_check_budgets.py moves with it.
    "reference-sprint.md": 868,  # +the compulsory checklist as loop step 9 (EP0192): the one place
                                 # the whole cycle is stated as a checkable set. Raised 724 -> 740
                                 # deliberately - the file was AT its +5% tolerance, so the step
                                 # could not land without saying so here.
                                 # +EP0130/0146/0150-0155 sprint-engine, +report-only lane partition/export
                                 # +the amend/material goal-review and seat-brief notes (EP0152/0153)
                                 # (Sprint 1 of the three-sprint run). FLAGGED for a structural
                                 # split: it is the largest reference and grows with the engine;
                                 # its Reading Guide anchors partial reads, so a split is safe.
                                 # +deferred operator decisions and the bounded close exit
                                 # (CR0369/CR0371), +the fixed per-sprint forecast term (CR0391)
                                 # - loop steps, not accretion; the file has a Reading Guide, so
                                 # partial reads stay anchored
                                 # +the close's fixed point as a guardrail (US0616/CR0527): the
                                 # rule that a finding surfaced during a close is filed and
                                 # deferred, and the command that refuses otherwise. A rule with
                                 # no gate behind it is a known-weak rule, so the statement ships
                                 # beside the gate rather than instead of it

# Recorded by `check_budgets.py --record`: reference-epic.md 1052 -> 1119; reference-story.md 1037 -> 1108; reference-code.md 911 -> 975; reference-outputs.md 781 -> 870; reference-decisions.md 724 -> 813; reference-test-best-practices.md 706 -> 789; reference-config.md 640 -> 696; reference-review.md 755 -> 820; reference-sprint.md 827 -> 856
# Recorded by `check_budgets.py --record`: reference-consult.md 635 -> 634; reference-prd.md 661 -> 660; reference-epic.md 1119 -> 1118; reference-story.md 1108 -> 1107; reference-code.md 975 -> 974; reference-outputs.md 870 -> 869; reference-decisions.md 813 -> 812; reference-test-best-practices.md 789 -> 788; reference-config.md 696 -> 695; reference-review.md 820 -> 819; reference-sprint.md 856 -> 855
# Recorded by `check_budgets.py --record`: reference-epic.md 1118 -> 1102; reference-story.md 1107 -> 1091
}


# ---------------------------------------------------------------- record / drift (US0657)

#: Trees with no line budget. REPORTED, never gated: a hard ceiling set on day one over a tree
#: nobody has been pruning fails on day one and is waived on day two, and a waived gate is worse
#: than a reported number because it looks like a gate. Counted over `*.md` only - `templates/`
#: is 7,412 lines over all files, and a total whose filter is unstated is one nobody can
#: reproduce.
UNBUDGETED_TREES = ("help", "best-practices", "templates")


def _measure(skill):
    """`{filename: line count}` for every reference, plus SKILL.md."""
    out = {}
    for path in sorted(skill.glob("reference-*.md")):
        out[path.name] = len(path.read_text(encoding="utf-8").splitlines())
    return out


STAMP_PREFIX = "# Recorded by `check_budgets.py --record`:"
#: How many `--record` runs the in-source history keeps. The trail is for a reader deciding
#: whether a ceiling moved recently, not an archive - git already holds every one of them.
HISTORY_KEEP = 5


def _allowlist_span(text: str, path) -> tuple[int, int]:
    """`(first, last)` line indices of the `ALLOWLIST` literal, or a NAMED failure.

    `next(...)` over a generator raises a bare `StopIteration` if the constant is ever renamed,
    which reaches the caller as a traceback with no sentence in it. A rewriter that has lost its
    anchor must say which anchor and in which file.
    """
    try:
        open_at = text.index("ALLOWLIST = {")
        close_at = text.index("\n}", open_at)
    except ValueError:
        raise SystemExit(
            f"check_budgets: no `ALLOWLIST = {{` ... `\\n}}` literal in {path} - `--record` "
            f"rewrites that block and will not guess at a replacement anchor") from None
    return text[:open_at].count("\n"), text[:close_at].count("\n")


def record_ceilings(root) -> list[str]:
    """Rewrite ALLOWLIST ceiling integers to the measured sizes. Returns what moved.

    Only the INTEGER is rewritten, per line, by a regex over the literal. Every pre-existing
    reason comment survives byte-identically and a new provenance line is APPENDED beneath the
    block - never edited into. That is the criterion rather than a nicety: the reasons CONTAIN
    their numbers (`Raised 705 -> 755`), so a tool that preserved them while moving the ceiling
    would leave an argument that is false about the ceiling it justifies. The history
    accumulates; nothing already written is rewritten.
    """
    skill = Path(root) / SKILL_DIR
    sizes = _measure(skill)
    src_path = Path(__file__)
    whole = src_path.read_text(encoding="utf-8")
    lines = whole.splitlines(keepends=True)
    # SCOPED TO THE ALLOWLIST LITERAL. Run line-wise over the whole source, the pattern rewrites
    # any ceiling-shaped line anywhere - including one inside a docstring, demonstrated in
    # review. This is a tool whose job is rewriting its own source, so the blast radius is the
    # thing to bound. `guide_justification_faults` below already scopes the same way.
    first, last = _allowlist_span(whole, src_path)
    moved: list[str] = []
    for i, line in enumerate(lines):
        if not (first <= i <= last):
            continue
        m = re.match(r'^(\s*)"([^"]+\.md)":\s*(\d+),(.*)$', line)
        if not m:
            continue
        indent, name, old, tail = m.group(1), m.group(2), int(m.group(3)), m.group(4)
        new = sizes.get(name)
        if new is None or new == old:
            continue
        lines[i] = f'{indent}"{name}": {new},{tail}\n'
        moved.append(f"{name} {old} -> {new}")
    if moved:
        # BOUNDED, and BENEATH the block it describes. An unbounded history above the allowlist
        # pushes the literal further down the file on every run, and the reader hits the audit
        # trail before the thing being audited. `HISTORY_KEEP` runs are kept; git holds the rest.
        stamp = "# Recorded by `check_budgets.py --record`: " + "; ".join(moved) + "\n"
        kept = [ln for ln in lines if ln.startswith(STAMP_PREFIX)]
        lines = [ln for ln in lines if not ln.startswith(STAMP_PREFIX)]
        history = (kept + [stamp])[-HISTORY_KEEP:]
        first, last = _allowlist_span("".join(lines), src_path)
        lines[last + 1:last + 1] = ["\n"] + history
        src_path.write_text("".join(lines), encoding="utf-8")
    return moved


def drift(root) -> list[tuple[str, int, int, float]]:
    """`(name, lines, ceiling, percent over)` for every file inside the +5% tolerance.

    The SET, not the worst offender: a report naming one member passes a single-member
    assertion while hiding the rest.
    """
    skill = Path(root) / SKILL_DIR
    out = []
    for name, n in _measure(skill).items():
        ceiling = ALLOWLIST.get(name)
        if ceiling is None or n <= ceiling:
            continue
        if n <= ceiling * CEILING_TOLERANCE:
            out.append((name, n, ceiling, round((n - ceiling) * 100.0 / ceiling, 2)))
    return sorted(out)


def tree_totals(root) -> dict:
    """`{tree: markdown line count}` - reported, with no threshold anywhere."""
    skill = Path(root) / SKILL_DIR
    out = {}
    for tree in UNBUDGETED_TREES:
        d = skill / tree
        out[tree] = sum(len(p.read_text(encoding="utf-8", errors="replace").splitlines())
                        for p in d.rglob("*.md")) if d.is_dir() else 0
    return out


def guide_justification_faults(root) -> list[str]:
    """Ceilings whose justification names a Reading Guide over a file that has none.

    The premise is fixed by MAKING IT TRUE - the guides are generated - rather than by deleting
    a sentence that is right about what the file needs.
    """
    skill = Path(root) / SKILL_DIR
    src = Path(__file__).read_text(encoding="utf-8")
    block = src[src.index("ALLOWLIST = {"):src.index("\n}", src.index("ALLOWLIST = {"))]
    faults = []
    current = None
    for line in block.splitlines():
        m = re.search(r'"([^"]+\.md)":', line)
        if m:
            current = m.group(1)
        if current and re.search(r"reading guide", line, re.I):
            target = skill / current
            if target.is_file() and "Reading Guide" not in target.read_text(encoding="utf-8"):
                faults.append(current)
    return sorted(set(faults))


def skill_description(text: str) -> str:
    """SKILL.md's frontmatter `description`, unquoted; "" when the page has no frontmatter.

    Reads the one-line form the shipped page uses, quoted or bare, and a folded or literal
    block (`>` or `|`) whose indented lines are joined with a space.
    """
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return ""
    lines = m.group(1).splitlines()
    for i, line in enumerate(lines):
        d = re.match(r"description:\s*(.*)$", line)
        if not d:
            continue
        value = d.group(1).strip()
        if value in (">", "|", ">-", "|-"):
            body = []
            for nxt in lines[i + 1:]:
                if nxt and not nxt[0].isspace():
                    break
                body.append(nxt.strip())
            return " ".join(b for b in body if b)
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        return value
    return ""


def always_loaded_faults(root) -> list[str]:
    """The size budgets on the files every call loads: AGENTS.md in chars, SKILL.md in estimated
    tokens and its description in chars. A tree with no AGENTS.md, such as a hook-test fixture,
    has nothing to hold to the first."""
    root = Path(root)
    faults = []
    agents = root / "AGENTS.md"
    if agents.is_file():
        n = len(agents.read_text(encoding="utf-8"))
        if n > AGENTS_MD_BUDGET:
            faults.append(f"AGENTS.md: {n} chars > {AGENTS_MD_BUDGET} budget - it is loaded on "
                          f"every call; move detail to CONTRIBUTING.md and link it")
    skill_md = root / SKILL_DIR / "SKILL.md"
    if skill_md.is_file():
        text = skill_md.read_text(encoding="utf-8")
        est = math.ceil(len(text) / CHARS_PER_TOKEN)
        if est > SKILL_MD_TOKEN_BUDGET:
            faults.append(f"SKILL.md: ~{est} tokens ({len(text)} chars at {CHARS_PER_TOKEN} a "
                          f"token) > {SKILL_MD_TOKEN_BUDGET} token budget - move detail to a "
                          f"reference page")
        desc = skill_description(text)
        if len(desc) > SKILL_DESCRIPTION_BUDGET:
            faults.append(f"SKILL.md: description {len(desc)} chars > "
                          f"{SKILL_DESCRIPTION_BUDGET} - it is listed in every session")
    return faults


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="repo root")
    parser.add_argument("--record", action="store_true",
                        help="rewrite ceiling INTEGERS to the measured sizes, preserving every "
                             "reason comment byte-identically and appending the provenance")
    parser.add_argument("--drift", action="store_true",
                        help="name every file inside the +5%% tolerance, and exit 0 - a file one "
                             "line from failing is worth seeing before it fails")
    args = parser.parse_args(argv)
    skill = Path(args.root) / SKILL_DIR

    if args.record:
        moved = record_ceilings(args.root)
        print(f"budgets: recorded {len(moved)} ceiling(s)"
              + (" - " + "; ".join(moved) if moved else " - nothing moved"))
        return 0

    if args.drift:
        band = drift(args.root)
        for name, n, ceiling, pct in band:
            print(f"  {name}: {n} lines, ceiling {ceiling}, {pct}% over - inside the +5% "
                  f"tolerance")
        print(f"budgets: {len(band)} file(s) inside the tolerance")
        for tree, total in tree_totals(args.root).items():
            print(f"  {tree}/: {total} markdown line(s) - REPORTED, no threshold")
        return 0

    errors: list[str] = []

    skill_md = skill / "SKILL.md"
    n = len(skill_md.read_text(encoding="utf-8").splitlines())
    if n >= SKILL_MD_BUDGET:
        errors.append(f"SKILL.md: {n} lines >= {SKILL_MD_BUDGET} budget")

    for path in sorted(skill.glob("reference-*.md")):
        n = len(path.read_text(encoding="utf-8").splitlines())
        ceiling = ALLOWLIST.get(path.name)
        if ceiling is None:
            if n > REFERENCE_BUDGET:
                errors.append(
                    f"{path.name}: {n} lines > {REFERENCE_BUDGET} budget "
                    f"(not allowlisted - split it, or allowlist deliberately)")
        elif n > ceiling * CEILING_TOLERANCE:
            errors.append(
                f"{path.name}: {n} lines > allowlisted ceiling {ceiling} +5% "
                f"({int(ceiling * CEILING_TOLERANCE)}) - shrink it or raise the ceiling deliberately")

    errors += always_loaded_faults(args.root)

    for name in guide_justification_faults(args.root):
        errors.append(f"{name}: its ceiling justification names a Reading Guide and the file "
                      f"has none - generate it with `docgen.py reading-guides`, or the "
                      f"argument for the ceiling is false about the file it justifies")

    for err in errors:
        print(f"BUDGET: {err}", file=sys.stderr)
    if not errors:
        print("All files within their budgets.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
