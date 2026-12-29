#!/usr/bin/env python3
"""Resolve the worker amigo for a delegated sub-agent, most-specific-first.

The sprint loop frames each delegated worker (build / test) as an amigo seat rather than
a generic agent. This resolver picks the identity to frame it with, most-specific-first:

  1. a role-matched project seat     - <root>/sdlc-studio/personas/seats/*.md whose DECLARED
     role matches the seat (the converged home; cards are named after people, so
     matched by the machine-readable `<!-- role: ... -->` field, never the filename or H1 prose)
  2. the legacy amigos file          - <root>/sdlc-studio/personas/amigos/<seat>.md
     (retired home; resolves only when no seat claims the role, with a migrate warning)
  3. the skill default amigo         - <skill>/templates/personas/amigos/<seat>.md
     (Dani / Sam / Lena, the zero-setup fallback)
  4. generic                         - no card; the contract prompt alone

`--skip-personas` forces the generic path. The framing is ALWAYS appended AFTER the concrete
contract (file list, ACs, gates) the caller supplies - it never replaces it. Independence is the
floor regardless of identity: the resolved worker is a separate instance from its reviewer, proven
by the critic author != reviewer gate. Read-only; pure stdlib.

The `resolve-consult` subcommand exposes the same declared-role chain to the consult workflow, so an
authored seat drives a consult too (not only a delegated worker). It resolves by declared role:
a role-matched project seat, else the skill default seat, else the generic enriched seat schema.

Every project seat card either path resolves is held to the persona standard first
(`persona_review.blocking`): a card that breaks a blocking rule, a missing review render among
them, or whose latest review failed raises StandardRefused, naming the card, each rule and the
one command to run next (or, when every other seat's card is held too, that no seat is clear),
and no other card stands in for it. `resolve` and `resolve-consult`
exit 1 on it; a card with no review, or changed since its PASS, frames as before with one
stderr line naming its review as owed. The shipped default and `--skip-personas` are never
judged and never read the review ledger.
"""
from __future__ import annotations

import argparse
import errno
import json
import os
import re
import stat
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import version_check  # noqa: E402
from lib import outside_text, sdlc_md  # noqa: E402
from lib.outside_text import say, trusted  # noqa: E402

SEATS = ("engineering", "qa", "product")
# Which render of the dual-render amigo card the caller wants framed.
RENDERS = ("build", "review")

# The machine-readable seat-role declaration. Keyed on, never the H1 prose or filename, so a
# seat card named after a person ("Sarah") still maps deterministically to its seat.
_ROLE_RE = re.compile(r"<!--\s*role:\s*([a-z][a-z0-9-]*)\s*-->", re.I)
# The review-render section headings a seat must carry to be framed for --render review.
_REVIEW_SECTIONS = ("Lens", "Pushes Back When", "Shadow")


class RenderError(RuntimeError):
    """A resolved seat card lacks the sections its requested render needs - a hard
    error, never a silent fallback to the generic default."""


class StandardRefused(RenderError):
    """A project seat card the persona standard holds from framing anything: it breaks a
    blocking rule or its latest review failed. A RenderError, so every caller that refuses a
    half-authored seat (refine, triage, the persona memory briefs) refuses this one the same
    way; the message names the card, each rule and the one command to run next, or that no
    other seat is clear to review it."""


class UnreadableCard(RenderError, PermissionError):
    """A project card, or the folder that may hold it, cannot be read, so whether the project gave
    the seat its own card is unknown. A RenderError, so every caller refuses it as it refuses a
    card it cannot use, and a PermissionError still."""

    def __init__(self, exc: PermissionError) -> None:
        super().__init__(f"{exc.filename or exc} cannot be read, so whether this project has its "
                         f"own card for the seat is unknown; make it readable - the resolver will "
                         f"not silently fall back to the shipped card")


class UnknownSeat(ValueError):
    """No card fills the seat a review brief was asked to frame: the project declares no such
    role and the skill ships none. A ValueError, so a caller that refuses a bad seat as it
    refuses any bad value keeps doing so."""


def _judge(root: Path | str, card: Path) -> None:
    """Hold a project seat card to the persona standard before it frames anything: raise
    StandardRefused when `persona_review.blocking` holds it, unless `personas.standard` is
    `report`, which names it on one stderr line and frames it; then name its review on stderr
    when one is owed."""
    import persona_review  # noqa: PLC0415 - sibling; it imports this module for the roster
    held = persona_review.blocking(root, card)
    if held:
        if persona_review.standard_mode(root) != "report":
            raise StandardRefused(persona_review.refusal(root, card, held))
        print(persona_review.report_line(root, card, held), file=sys.stderr)
    owed = persona_review.review_owed(root, card)
    if owed:
        print(owed, file=sys.stderr)


def card_role(path: Path | str) -> str | None:
    """The declared role of a card from its `<!-- role: ... -->` field, lower-cased, or None.

    Reads the declared field only - never the H1 prose or the filename - so resolution is
    deterministic at the boundary (a renamed heading or a person-named file cannot mislead it).
    The field is ASCII, so a byte elsewhere on the card that is not UTF-8 is read as replaced
    and never hides it, nor stops a roster read over every card."""
    try:
        text = Path(path).read_bytes().decode("utf-8", errors="replace")
    except OSError:
        return None
    return _role_in(text)


def _role_in(text: str) -> str | None:
    m = _ROLE_RE.search(text)
    return m.group(1).lower() if m else None


def unreadable_folder(root: Path | str) -> str:
    """The refusal naming the first folder of persona cards, or the folder above them, that cannot
    be read, else "". A command that lists cards asks this first: `Path.is_dir` raises below such
    a folder, and `glob` finds nothing in it, which reads as a project with no cards."""
    top = Path(root) / "sdlc-studio" / "personas"
    for folder in (top.parent, top, *(top / name for name in ("amigos", "memory", "seats",
                                                              "stakeholders"))):
        if os.path.isdir(folder) and not os.access(folder, os.R_OK | os.X_OK):
            return (f"{folder} cannot be read, so which persona cards this project has is unknown; "
                    f"make it readable")
    return ""


def _on_disk(path: Path, folder: bool = False) -> Path | None:
    """`path` when it is a file (a folder, for `folder`), else None. A reviewer id too long for a
    file name names no card. One the system will not let us look at may be there, so it raises
    UnreadableCard, which `Path.is_file` answers as not there from Python 3.14 on."""
    try:
        mode = os.stat(path).st_mode
    except (FileNotFoundError, NotADirectoryError, ValueError):     # ValueError: a null in the name
        return None
    except PermissionError as exc:
        raise UnreadableCard(exc) from exc
    except OSError as exc:
        if exc.errno not in (errno.ENAMETOOLONG, errno.ELOOP):
            raise
        return None
    return path if (stat.S_ISDIR if folder else stat.S_ISREG)(mode) else None


def _card_text(path: Path) -> str:
    """The text of a project card; UnreadableCard when it cannot be read."""
    try:
        return path.read_bytes().decode("utf-8", errors="replace")
    except PermissionError as exc:
        raise UnreadableCard(exc) from exc


def project_card(root: Path | str, seat: str) -> Path | None:
    """An explicit practitioner amigo override at the legacy filename path, if present."""
    card = _on_disk(Path(root) / "sdlc-studio" / "personas" / "amigos" / f"{seat}.md")
    if card is not None:
        _card_text(card)
    return card


def seat_card(root: Path | str, seat: str) -> Path | None:
    """A project review seat whose DECLARED role matches `seat`, from personas/seats/.

    Cards are named after people, so the match is on the declared `role:` field,
    never the filename. Two cards claiming one role: pick deterministically (lexical by filename)
    and warn. Zero claiming it: return None so resolve_card falls through to the default. A card or
    a folder that cannot be read may claim it, so it raises UnreadableCard. Read-only."""
    sdir = Path(root) / "sdlc-studio" / "personas" / "seats"
    if _on_disk(sdir, folder=True) is None:
        return None
    try:    # `iterdir`, not `glob`: a folder that cannot be read may hold it, and `glob` finds none
        cards = sorted(p for p in sdir.iterdir() if p.match("*.md"))
    except PermissionError as exc:
        raise UnreadableCard(exc) from exc
    # the text, not `card_role`, which answers None for a card it cannot read
    matches = [p for p in cards if _on_disk(p) and _role_in(_card_text(p)) == seat]
    if not matches:
        return None
    if len(matches) > 1:
        names = ", ".join(p.name for p in matches)
        outside_text.tell("warning: {count} seat cards declare role '{seat}' ({names}); using "
                          "{first} (lexical-first). Declare one card per role to remove the "
                          "ambiguity.", count=len(matches), seat=seat, names=names,
                          first=matches[0].name, to=sys.stderr)
    return matches[0]


def roleless_cards(root: Path | str) -> list[Path]:
    """The project's seat cards that declare no role: resolution can never reach them. A folder
    that cannot be looked at gives none (`os.path.isdir`; `Path.is_dir` may raise for it)."""
    sdir = Path(root) / "sdlc-studio" / "personas" / "seats"
    return sorted(p for p in sdir.glob("*.md") if card_role(p) is None) if os.path.isdir(sdir) else []


def seat_roster(root: Path | str) -> list[str]:
    """Every seat a card can be resolved for: the shipped seats, then the project's declared
    roles. One that cannot be read adds none, and `resolve_card` is what refuses it."""
    sdir = Path(root) / "sdlc-studio" / "personas" / "seats"
    declared = {card_role(p) for p in sdir.glob("*.md")} if os.path.isdir(sdir) else set()
    return list(SEATS) + sorted(r for r in declared - set(SEATS) if r)


def default_card(seat: str) -> Path | None:
    """The skill's shipped default amigo card, if present."""
    skill = version_check.skill_root()
    if not skill:
        return None
    p = Path(skill) / "templates" / "personas" / "amigos" / f"{seat}.md"
    return _on_disk(p)


def generic_schema() -> Path | None:
    """The generic enriched seat schema - the consult fallback when no seat fills the role."""
    skill = version_check.skill_root()
    if not skill:
        return None
    p = Path(skill) / "templates" / "personas" / "amigo-template.md"
    return p if p.is_file() else None


def _has_review_render(path: Path) -> bool:
    """True if the card carries every review-render section heading."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return False
    return all(re.search(rf"^##+\s+{re.escape(s)}\b", text, re.M) for s in _REVIEW_SECTIONS)


def resolve_card(root: Path | str, seat: str, skip_personas: bool = False,
                 render: str = "build") -> Path | None:
    """The most-specific card for a seat, seats-first: a role-matched personas/seats/
    card is THE project home and always wins; a legacy personas/amigos/ card resolves
    only as a warned fallback when no seat claims the role; else the skill default,
    else None (generic). `skip_personas` short-circuits to None.

    A resolved PROJECT seat card is held to the persona standard for either render (`_judge`):
    one that breaks a blocking rule, a missing review render among them, or whose latest review
    failed raises StandardRefused - never a silent fallback to the default. A legacy amigos
    card lacking its review render raises RenderError for `render="review"`. The shipped
    default cards are never judged."""
    if skip_personas:
        return None
    # Converged home: a declared-role seat card is THE project
    # authority. The legacy personas/amigos/<seat>.md path resolves only when no seat
    # claims the role - the old amigos-first order silently shadowed every authored or
    # generated seat on projects that had been through `project upgrade`.
    card = seat_card(root, seat)
    if card is not None:
        _judge(root, card)
    if card is None:
        card = project_card(root, seat)
        if card is not None:
            outside_text.tell("warning: resolved legacy card {card} - personas/amigos/ is the "
                              "retired home; migrate the card to personas/seats/ with a declared "
                              "`<!-- role: {seat} -->` (project upgrade migrates it "
                              "mechanically)", card=trusted(card, "place"), seat=seat,
                              to=sys.stderr)
        # The card named for the seat is the one its author meant; without the role line it
        # is never matched, and the fallback below would stand in for it unannounced.
        named = Path(root) / "sdlc-studio" / "personas" / "seats" / f"{seat}.md"
        if named in roleless_cards(root):
            used = card or default_card(seat)
            what = (f"the shipped {seat} card was used ({used})" if card is None and used
                    else f"{used} was used" if used else "no card resolved")
            outside_text.tell("warning: seat card {named} declares no role (no `<!-- role: "
                              "{seat} -->` line), so {what}; add the line to brief from it",
                              named=trusted(named, "place"), seat=seat, what=what, to=sys.stderr)
    if card is not None:
        if render == "review" and not _has_review_render(card):
            raise RenderError(outside_text.own(
                "seat card {card} (role '{seat}') is missing its review render ({sections}); "
                "fill it or remove the card - the resolver will not silently fall back to the "
                "generic default.", card=trusted(card, "place"), seat=seat,
                sections=trusted(', '.join(_REVIEW_SECTIONS), "word")))
        return card
    return default_card(seat)


def review_card(root: Path | str, seat: str) -> Path:
    """The charter a review seat adopts, for each review brief that frames one (`critic.py
    brief` and `sprint.py goal-review brief --seat`): the project card whose declared `role:` is
    the seat, else the shipped default, so a fresh project briefs its review on the shipped team.
    A project card is held to the persona standard as `resolve_card` holds it, raising
    StandardRefused. A seat with no card anywhere raises UnknownSeat
    naming the seats that have one (`seat_roster`) and any card that declares no role, rather
    than letting a brief go out without a charter."""
    card = resolve_card(root, seat)
    if card is None:
        roleless = "".join(f"; {p} declares no role" for p in roleless_cards(root))
        raise UnknownSeat(outside_text.own(
            "no seat card for {seat} - neither the project nor the skill carries one (seats: "
            "{seats}{roleless})", seat=repr(seat), seats=', '.join(seat_roster(root)),
            roleless=roleless))
    return card


def resolve_consult(root: Path | str, role: str) -> Path | None:
    """The seat card a consult runs against, by declared `role:`, most-specific-first:
    a project review seat whose declared role matches, else the skill default seat for that role,
    else the generic enriched seat schema. Reuses the delegation chain (`seat_card` keys on the
    declared field, never the filename or H1 prose), so consult and delegation honour the same
    authored seat.

    A matched PROJECT seat is held to the persona standard first (`_judge`): one missing its
    review render, breaking any other blocking rule or whose latest review failed raises
    StandardRefused, never a silent fallback to the generic schema. The shipped default and the
    generic schema are never judged."""
    card = seat_card(root, role)
    if card is not None:
        _judge(root, card)
        return card
    return default_card(role) or generic_schema()


# The Three-Amigos panel per ceremony. The ORDER encodes who leads: `refine` is engineering-led
# (a request is largely a build breakdown), `triage` is QA-led (is it reproducible? what is the
# real defect?). The whole panel weighs in; the lead is named first. One definition, so refine and
# triage resolve the same seats the same way.
REFINE_PANEL = ("engineering", "product", "qa")
TRIAGE_PANEL = ("qa", "engineering", "product")


def seat_name(card: Path | None, role: str) -> str:
    """The human name of a seat from its card H1 (`# Dani Okafor - Engineering amigo` -> 'Dani
    Okafor'), or the capitalised role when there is no card (the `--skip-personas` / generic path),
    so a consult always has a name to attribute a question to."""
    if card is not None:
        try:
            fence: tuple[str, int] | None = None
            for ln in card.read_text(encoding="utf-8").splitlines():
                # skip fenced code by the ONE shared CommonMark rule: a `# x` inside a block is
                # not the H1, and a toggle released a longer block on its inner fence
                fence, is_fence_line = sdlc_md.fence_step(ln.lstrip(), fence)
                if is_fence_line or fence is not None:
                    continue
                if ln.startswith("# "):
                    return ln[2:].split(" - ", 1)[0].strip() or role.capitalize()
        except OSError:
            pass
    return role.capitalize()


def amigo_panel(root: Path | str, roles, *, skip_personas: bool = False,
                render: str = "review") -> list[dict]:
    """Resolve each role in `roles` to its named amigo seat for a consult, IN ORDER (the first is
    the lead). Returns `[{role, seat, card_path, framing}]`. `skip_personas` yields `card=None` and
    empty framing throughout - a byte-equivalent, unframed panel - so the flag is honoured the same
    way `frame` already honours it. A matched PROJECT seat missing its review render raises
    RenderError (never a silent generic fallback), exactly as `resolve_consult` does."""
    panel: list[dict] = []
    for role in roles:
        card = None if skip_personas else resolve_consult(root, role)
        panel.append({"role": role, "seat": seat_name(card, role),
                      "card_path": str(card) if card else None,
                      "framing": frame(card, role, render, root=root)})
    return panel


def consult(root: Path | str, roles, questions, *, skip_personas: bool = False) -> dict:
    """A structured Three-Amigos consult over a set of open questions: the resolved `panel` (named
    seats, lead first) and the `questions` to take to it. The questions go to the WHOLE panel -
    each amigo weighs in by their lens - rather than auto-assigning a question to one seat, a guess
    the tool has no basis to make. Blank questions are dropped. An empty question list still
    resolves the panel, so a caller can name who WOULD be consulted. Returns
    `{panel, questions, seats, lead}`; `lead` is the first seat (the ceremony's leading lens)."""
    qs = [q for q in (questions or []) if str(q).strip()]
    full = amigo_panel(root, roles, skip_personas=skip_personas)
    # A consult SUMMARY names the seats; it does NOT carry each seat's full charter body (the
    # multi-KB `framing`). refine/triage store and record only the names, so dumping the framing
    # into their `--format json` was dead weight. An agent that actually RUNS the consult resolves
    # the framing itself via `amigo_panel` / `resolve-consult`. So the summary drops it here.
    p = [{k: v for k, v in x.items() if k != "framing"} for x in full]
    return {"panel": p, "questions": qs, "seats": [x["seat"] for x in p],
            "lead": p[0]["seat"] if p else None}


@outside_text.one_way_out(rule=True)
def frame(card: Path | None, seat: str, render: str, *, root: Path | str | None = None) -> str:
    """The framing text to append after the caller's concrete contract. Empty string for
    the generic path, so `--skip-personas` yields a byte-equivalent contract. Given the project
    `root`, the seat's own live learnings come between the note and the card, in a block
    labelled with the render (`persona_memory.brief_block`), so the framing still ends with the
    card; a caller passing no root gets the card alone."""
    if card is None:
        return ""
    body = trusted(card.read_text(encoding="utf-8"), "charter")
    if root is not None:
        import persona_memory  # noqa: PLC0415 - sibling; it imports this module for the roster
        body = persona_memory.brief_block(root, seat, render) + say("\n\n---\n\n") + body
    note = (
        say("\n\n---\n\nYou are the {seat} amigo. Adopt the charter below as your working stance "
            "(the {render} render). It is a disposition layer ONLY: the concrete contract it comes "
            "with - the file list, the acceptance criteria, and the quality gates - is law and is never "
            "overridden by it. You are a separate instance from your reviewer; you never sign off your own work.\n\n",
            seat=trusted(seat, "seat") if root is None or seat in seat_roster(root) else seat,
            render=trusted(render, "word"))
    )
    return note + body


def cmd_resolve(args: argparse.Namespace) -> int:
    # A worker can be framed for a shipped seat or any role a project seat card declares
    # (`seat_roster`, the list `critic.py brief` names when it refuses a seat); a card that
    # declares no role is named, since the role its author meant is never listed.
    roster = seat_roster(args.root)
    if args.seat not in roster:
        try:    # the list leaves out a card that cannot be read, which may be this seat's
            if not args.skip_personas and seat_card(args.root, args.seat) is None:
                project_card(args.root, args.seat)
        except UnreadableCard as exc:
            outside_text.tell("error: {exc}", exc=exc, to=sys.stderr)
            return 1
        roleless = "".join(f"; {p} declares no role" for p in roleless_cards(args.root))
        outside_text.tell("unknown seat '{seat}' (expected: {roster}{roleless})",
                          seat=trusted(args.seat, "given"), roster=', '.join(roster),
                          roleless=roleless, to=sys.stderr)
        return 2
    try:
        card = resolve_card(args.root, args.seat, args.skip_personas, args.render)
    except RenderError as exc:
        outside_text.tell("error: {exc}", exc=exc, to=sys.stderr)
        return 1
    if getattr(args, "format", "text") == "json":
        print(json.dumps({"seat": args.seat, "render": args.render,
                          "card_path": str(card) if card else None,
                          "framing": frame(card, args.seat, args.render, root=args.root)},
                         indent=2))
        return 0
    if args.path_only:
        # a path the resolver made, for a script to open
        outside_text.tell("{card}", card=trusted(card, "place") if card else "")
        return 0
    print(frame(card, args.seat, args.render, root=args.root))
    return 0


_CONSULT_LINE_RE = re.compile(r"(?m)^>?\s*\*\*Consulted:\*\*.*$")
_CONSULT_SECTION_RE = re.compile(r"(?ms)^## Amigo Consult\b.*?(?=^## |\Z)")


def record_consult(path: Path | str, result: dict, today: str) -> bool:
    """Record on the artefact WHICH amigo seats were consulted and the open questions, so a consult
    leaves an audit trail on the request/Issue itself, not only in stdout. Writes a machine-readable
    `> **Consulted:**` metadata line (named seats + date) and an idempotent `## Amigo Consult`
    section listing the questions and the panel (lead named first). Both are UPDATED IN PLACE on a
    re-run, never duplicated. A no-op (returns False) when there were no open questions - a consult
    with nothing to settle leaves no trace. Uses `lib.sdlc_md` writers, so it honours the same
    atomic-write and Status-anchoring the link writers do."""
    from lib import sdlc_md as _md
    p = Path(path)
    questions = [q for q in (result.get("questions") or []) if str(q).strip()]
    panel = result.get("panel") or []
    if not questions or not panel:
        return False
    # Collapse each question to a single line before rendering: a question carrying an embedded
    # newline + `## ` would otherwise inject a fake heading into the section, which the
    # section-bounded-by-`^## ` regex then splits on - duplicating the injected block on every
    # re-run and breaking idempotency. A question is one line by contract, so this only ever
    # normalises a malformed one.
    questions = [" ".join(str(q).split()) for q in questions]
    seats = ", ".join(x["seat"] for x in panel)
    lead = result.get("lead")
    line = f"> **Consulted:** {seats} ({today})"
    text = p.read_text(encoding="utf-8")
    text = (_CONSULT_LINE_RE.sub(line, text, count=1) if _CONSULT_LINE_RE.search(text)
            else None)
    if text is None:                       # no line yet: anchor it after Status
        _md.insert_after_status(p, line)
        text = p.read_text(encoding="utf-8")
    roster = ", ".join(f"{x['seat']} ({x['role']}{', lead' if x['seat'] == lead else ''})"
                       for x in panel)
    section = (f"## Amigo Consult\n\n"
               f"_Consulted {today}: {roster}. Settle before building._\n\n"
               + "".join(f"- {q}\n" for q in questions))
    if _CONSULT_SECTION_RE.search(text):
        text = _CONSULT_SECTION_RE.sub(section + "\n", text, count=1)
    else:
        text = text.rstrip("\n") + "\n\n" + section
    # One newline at end of file: the section's last line already ends in one, and a section
    # that closes the file must not leave a blank line after it (markdownlint MD012).
    _md.atomic_write(p, text.rstrip("\n") + "\n")
    return True


#: The panels by ceremony. `signoff` is retired and refused by name in `main`.
PANELS = {"refine": REFINE_PANEL, "triage": TRIAGE_PANEL}
RETIRED_CEREMONIES = {
    "signoff": "the operator signs the run once with `sprint.py sign`, so no sign-off panel is "
               "assigned or recorded",
}


def cmd_panel(args: argparse.Namespace) -> int:
    """Print the ceremony's panel, lead first. With questions, the next line says to brief one
    agent per seat and take every question to each, naming the per-seat `resolve` command
    unless `--skip-personas` leaves the seats unframed; then the questions, one per line.
    `--format json` prints the consult whole."""
    roles = PANELS[args.ceremony]
    try:
        result = consult(args.root, roles, args.question or [], skip_personas=args.skip_personas)
    except RenderError as exc:
        outside_text.tell("error: {exc}", exc=exc, to=sys.stderr)
        return 1
    if getattr(args, "format", "text") == "json":
        print(json.dumps(result, indent=2))
        return 0
    named = ", ".join(f"{p['seat']} ({p['role']})" for p in result["panel"])
    lead = result["lead"]
    outside_text.tell("{ceremony} amigo panel ({lead} leads): {named}",
                      ceremony=trusted(args.ceremony, "word"), lead=lead, named=named)
    if result["questions"]:
        how = "" if args.skip_personas else outside_text.own(
            " with `persona_resolve.py resolve --seat <role> --render review`")
        outside_text.tell("brief one agent per seat{how} and take these {count} question(s) to "
                          "each:", how=how, count=len(result['questions']))
        for q in result["questions"]:
            print(f"  - {q}")
    return 0


def cmd_resolve_consult(args: argparse.Namespace) -> int:
    try:
        card = resolve_consult(args.root, args.role.lower())
    except RenderError as exc:
        outside_text.tell("error: {exc}", exc=exc, to=sys.stderr)
        return 1
    if args.path_only:
        # a path the resolver made, for a script to open
        outside_text.tell("{card}", card=trusted(card, "place") if card else "")
        return 0
    print(frame(card, args.role.lower(), "review", root=args.root))
    return 0


def build_parser() -> argparse.ArgumentParser:
    """The parser, as a module-level function so the surface can be enumerated without
    running the command. `lib/surface.py` walks every one of these; a parser built inside
    `main()` is invisible to it, which is a verb no coverage number can count."""
    parser = argparse.ArgumentParser(description="Resolve the worker amigo for a delegated sub-agent.")
    sub = parser.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("resolve", help="Print the framing for a seat (most-specific-first).")
    r.add_argument("--seat", required=True,
                   help=f"a shipped seat ({', '.join(SEATS)}) or a role a project seat card "
                        f"declares")
    r.add_argument("--render", default="build", choices=RENDERS, help="dual-render: build or review")
    r.add_argument("--root", default=".", help="project root")
    r.add_argument("--skip-personas", action="store_true", help="force the generic path (no framing)")
    r.add_argument("--path-only", action="store_true", help="print the resolved card path, not its body")
    sdlc_md.add_format_arg(r)
    r.set_defaults(func=cmd_resolve)
    c = sub.add_parser("resolve-consult",
                       help="Resolve the seat a consult runs against, by declared role (review render).")
    c.add_argument("--role", required=True, help="the declared seat role to resolve (e.g. engineering, qa, product, ux)")
    c.add_argument("--root", default=".", help="project root")
    c.add_argument("--path-only", action="store_true", help="print the resolved card path, not its body")
    c.set_defaults(func=cmd_resolve_consult)
    pn = sub.add_parser("panel",
                        help="Resolve the Three-Amigos panel for a ceremony (refine/triage) and "
                             "the seats questions go to (lead named first).")
    pn.add_argument("--ceremony", required=True, choices=tuple(PANELS))
    pn.add_argument("--question", action="append", metavar="TEXT",
                    help="an open question for the panel. Repeatable.")
    pn.add_argument("--root", default=".", help="project root")
    pn.add_argument("--skip-personas", action="store_true", help="force the generic path (no framing)")
    sdlc_md.add_format_arg(pn)
    pn.set_defaults(func=cmd_panel)
    # Uniform family grammar: `--root` valid before OR after the verb, with the
    # per-subcommand copies re-pointed to SUPPRESS so a value given first is not
    # clobbered by a subparser default. Must run AFTER every subparser exists.
    sdlc_md.add_global_root(parser)
    return parser


def _retired_ceremony(argv: list[str]) -> str | None:
    """The retired ceremony `panel` is asked for, or None. Read before the parser, whose bare
    `invalid choice` would not say the ceremony is gone or what replaced it."""
    pre = argparse.ArgumentParser(add_help=False, exit_on_error=False)
    pre.add_argument("--root")
    pre.add_argument("--ceremony")
    pre.add_argument("verb", nargs="?")
    try:
        known, _rest = pre.parse_known_args(argv)
    except argparse.ArgumentError:
        return None
    return known.ceremony if known.verb == "panel" and known.ceremony in RETIRED_CEREMONIES \
        else None


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else list(argv)
    if retired := _retired_ceremony(argv):
        outside_text.tell("error: `persona_resolve.py panel --ceremony {retired}` is retired - "
                          "{why}. Nothing was written.", retired=trusted(retired, "word"),
                          why=trusted(RETIRED_CEREMONIES[retired], "text"), to=sys.stderr)
        return 2
    parser = build_parser()
    args = parser.parse_args(argv)
    # Resolve the root ONCE and write it back, so every verb below anchors on the tree the
    # run belongs to. The family default `.` means "work it out from here", not "the cwd
    # is the project": otherwise a run from a subdirectory acts on a stray tree and exits 0.
    args.root = str(sdlc_md.resolve_root(args))
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(outside_text.run(main, catch=False))
