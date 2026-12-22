"""The one table that says which vendor family a model id belongs to, and the one rule that
merges the two review settings that read it.

`family` answers `anthropic`, `openai`, `google` or `unknown`. An id the table does not list is
`unknown`: it is never guessed into a family and never refused for being no vendor's model, so a
harness with one model and no tier map (Copilot on grok-4.7) records `unknown` and carries on.
Each family is a list of id prefixes, matched case-insensitively, so `claude-` covers
`claude-opus-5-5` and Copilot's dotted `claude-sonnet-5.5` alike.

`review.reviewer_family` (`any` or `different`) and `review.cross_family` (`off`, `warn` or
`block`) both ask whether a verdict's reviewer and its author share a family, and both resolve
families here. `strictest` merges them: `different` refuses, `block` and `warn` act weaker, `any`
and `off` do nothing, and the stricter value holds whichever setting spelt it. `refusal` is the
one message a refused verdict carries, naming both settings when both are set.
"""
from __future__ import annotations

import re

UNKNOWN = "unknown"
ANTHROPIC, OPENAI, GOOGLE = "anthropic", "openai", "google"
#: Family -> the id prefixes that name it. The only table: nothing else resolves a family.
FAMILIES: dict[str, tuple[str, ...]] = {
    ANTHROPIC: ("claude-",),
    OPENAI: ("gpt-", "chatgpt-", "codex-", "o1", "o3", "o4"),
    GOOGLE: ("gemini-", "gemma-"),
}
#: A model id as a `Source` token carries it: no space, no pipe.
ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/@+-]*")

REVIEWER_FAMILY, CROSS_FAMILY = "review.reviewer_family", "review.cross_family"
REVIEWER_VALUES, CROSS_VALUES = ("any", "different"), ("off", "warn", "block")
REFUSE = "different"
#: How hard each value acts, none first; the merged setting is the highest of the two.
_ORDER = ("any", "off", "warn", "block", REFUSE)


def family(model: str | None) -> str:
    """The family `model` belongs to, or `unknown` for an id the table does not list (or none)."""
    name = str(model or "").strip().lower()
    for fam, prefixes in FAMILIES.items():
        if name and name.startswith(prefixes):
            return fam
    return UNKNOWN


def strictest(reviewer_family: str, cross_family: str) -> str:
    """The stricter of the two settings' values: `different`, `block` or `warn`; `any` when
    neither asks for anything."""
    top = max((reviewer_family, cross_family),
              key=lambda v: _ORDER.index(v) if v in _ORDER else 0)
    return top if top in ("warn", "block", REFUSE) else "any"


def refusal(reviewer_family: str, cross_family: str, author_model: str | None,
            reviewer_model: str | None, waiver: str | None = None) -> str | None:
    """Why a verdict by `reviewer_model` on work by `author_model` must not be recorded under
    the two settings, or None. Only the merged value `different` refuses, so it wins over any
    `cross_family` value, and one refusal names both settings. A side whose family is `unknown`
    is admitted only by a recorded `waiver`."""
    if strictest(reviewer_family, cross_family) != REFUSE:
        return None
    named = (f"{REVIEWER_FAMILY}: {REFUSE}" if cross_family == "off" else
             f"{REVIEWER_FAMILY}: {REFUSE} and {CROSS_FAMILY}: {cross_family}, the stricter "
             f"of which, {REFUSE}, holds,")
    fams = (family(author_model), family(reviewer_model))
    if UNKNOWN in fams:
        if waiver:
            return None
        sides = [f"the {who} model {model or UNKNOWN}" for who, model, fam in
                 (("author's", author_model, fams[0]), ("reviewer's", reviewer_model, fams[1]))
                 if fam == UNKNOWN]
        return (f"{' and '.join(sides)} reads unknown: the family table does not list it, or "
                f"none was recorded, and an id is never guessed into a family. Under {named} an "
                f"unknown family is admitted only with a recorded waiver: --family-waiver "
                f"<decision id>")
    if fams[0] == fams[1]:
        return (f"the reviewer's model {reviewer_model} and the author's model {author_model} "
                f"are both {fams[0]}; under {named} a verdict from the author's own family is "
                f"refused")
    return None
