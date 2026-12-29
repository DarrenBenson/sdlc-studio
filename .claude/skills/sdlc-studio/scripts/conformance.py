#!/usr/bin/env python3
"""SDLC Studio lifecycle-conformance check.

Asserts each unit (story) passed through the required lifecycle stages -
decomposed (an Epic link), specified (at least one AC), verifiable (a `Verify:`
line), and for Done stories: verified (AC marked `Verified: yes/manual`),
reconciled (no index drift, via reconcile), and critiqued (a committed APPROVE from
a critic whose reviewer id differs from the unit's author id, via critic.py). The
critic stage is an independence gate: a self-review, or a verdict with no recorded
author, never clears Done - and that floor applies to generic workers too, not only
persona-framed ones. Exits non-zero on any non-conformant unit, so the sprint loop
cannot mark a unit Done with a stage silently skipped - including skipping the critic
or self-reviewing it.

A stage a project has WAIVED through the decisions log (`decisions.py waive --subject
rule:conformance:<stage>[:<unit-or-range>]`) is reported as waived, naming the decision,
rather than counted as a fault: the lane's own remedy text recommends a waiver, so a waiver
it could not read made the gate recommend a no-op. The waiver is read from the log and is
therefore independent of any diff scope, because a close runs on a clean tree and that is
exactly when it is needed. Read-only; pure stdlib.
"""
from __future__ import annotations

import argparse
import functools
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import outside_text, sdlc_md, tiers  # noqa: E402
import reconcile  # noqa: E402  (sibling scripts; scripts dir is on sys.path)
import critic  # noqa: E402
import decisions  # noqa: E402  (the recorded waivers: a rule the project waived is not a finding)
import doc_coverage  # noqa: E402  (the `documented` stage)
try:
    import verify_ac  # noqa: E402  (stamp resolution; a green on a dead pointer is not one)
except ImportError:  # pragma: no cover - conformance must survive a partial install
    verify_ac = None

_PLACEHOLDER = re.compile(r"\{\{[^}]*\}\}")
# A bullet's fillable value: strip the leading marker (checkbox, **Label:**) -> group(1).
_BULLET_VAL = re.compile(r"^\s*[-*]\s+(?:\[[ xX]\]\s+)?(?:\*\*[^*]+\*\*:?\s*)?(.*)$")

# The lifecycle stages this check judges, in report order - its finding-kind vocabulary.
# Every stage here can appear in a unit's `missing` list, so the remediation registry
# (sdlc_md.REMEDIATION["conformance"]) must carry a hint for each; a guard derives its
# expected key set from this tuple, so registry and check cannot drift out of step. The
# first three apply to every story; the rest are required only once a story is Done.
ALWAYS_STAGES = ("decomposed", "specified", "verifiable")
#: Story statuses BEFORE the Definition-of-Ready bar: an ungroomed story needs only `decomposed`,
#: not the AC stages (specified/verifiable), so a fresh refine output with placeholder ACs is
#: conformant until it is groomed to Ready.
_PRE_GROOMED_STORY_STATUS = ("Proposed", "Draft")


def retired_story_statuses() -> set[str]:
    """The story statuses that retire a story UNBUILT: the members of its terminal set reached by
    a ruling rather than by delivery (Won't Implement, Superseded - not Done).

    Such a story owes `decomposed` alone, like a pre-groomed one: there is nothing to specify or
    verify for work nobody will do, and demanding criteria of it refused the very commit that
    retired an ungroomed refine skeleton. Read from `sdlc_md` at call time rather than held here
    as a list, so a terminal status `is_decision_terminal` recognises moves this set when it is
    added or dropped. A new terminal word that predicate does not recognise (Retired, say) is
    charged every stage until the predicate is taught it.
    Done is untouched - a delivered story still owes every stage."""
    return {s for s in sdlc_md.terminal_statuses("story") if sdlc_md.is_decision_terminal(s)}


DONE_STAGES = ("verified", "reconciled", "critiqued", "documented", "promoted")
STAGES = ALWAYS_STAGES + DONE_STAGES

#: The stages a diff-scoped run does NOT judge for a unit outside the diff. Both need an
#: expensive per-unit probe - `verified` resolves every recorded stamp against the test tree,
#: `critiqued` walks the critic and sign-off ledgers - and together they are the bulk of a
#: whole-workspace run's cost. A scoped-out unit records them as None ("not judged"), never as a
#: pass: a stage nobody examined must not read as one that cleared. Every other stage is derived
#: from the file's own text or from repo-wide facts already computed once, so it costs nothing
#: to keep judging and stays reported for every unit.
UNJUDGED_WHEN_SCOPED = ("verified", "critiqued")

#: The rules this lane honours a recorded waiver for, DERIVED from the stage vocabulary above:
#: one rule per stage, so a stage added to STAGES is waivable without a second list here
#: remembering to grow. `decisions.py` reads this to validate a waiver at record time, which is
#: the only reason an operator ever learns the spelling before the row is already inert.
WAIVABLE_RULES = tuple(f"conformance:{stage}" for stage in STAGES)
#: The decision-cell stem a waiver of this lane carries: `waiver: rule:conformance:<stage>[:scope]`.
WAIVER_SUBJECT_STEM = "rule:conformance:"


def _scope_covers(scope: str, rid: str) -> bool:
    """Whether a waiver's scope tail covers this unit.

    Three forms and no fourth: absent (the stage is waived for every unit), one normalised id,
    or an inclusive `<id>-<id>` range - the shape an inherited cohort actually has. A tail that
    resolves to none of them covers NOTHING, so a misspelled scope narrows to nobody rather
    than widening to everybody; the record-time refusal is what makes that visible.
    """
    if not scope:
        return True
    # The single-id reading is tried FIRST, because a v3 ULID id (`US-01JQK3F8`) contains the
    # same dash a range does: parsing for the range first would read that scope as a range from
    # `US` to `01JQK3F8`, resolve neither, and cover nothing - a waiver silently naming no unit,
    # on exactly the newest ids, which is the shape BG0318 already cost this gate once.
    if sdlc_md.norm_id(scope) == sdlc_md.norm_id(rid):
        return True
    lo, sep, hi = scope.partition("-")
    if sep:
        lo_n, hi_n, num = (sdlc_md.id_number(lo.strip()), sdlc_md.id_number(hi.strip()),
                           sdlc_md.id_number(rid))
        return None not in (lo_n, hi_n, num) and lo_n <= num <= hi_n
    return False


def scope_tail_error(scope: str) -> str | None:
    """Why a waiver's scope tail resolves to no unit, or None when it can resolve to one.

    The RECORD-time counterpart of `_scope_covers`, and derived from it rather than a second
    reading of the grammar: a tail this refuses is one `_scope_covers` could never match. The
    same three forms and no fourth - absent, one id, an inclusive `<id>-<id>` range.

    Without this, `rule:conformance:critiqued:pre-two-role` records clean and covers NOTHING:
    the rule half is validated, the tail is not, so a waiver that silently exempts nobody looks
    exactly like one that works. Worse than a refused waiver, because the gate it was meant to
    quiet stays red and the record says the question was settled.
    """
    if not scope:
        return None
    if sdlc_md.id_number(scope) is not None:
        return None
    lo, sep, hi = scope.partition("-")
    if sep and None not in (sdlc_md.id_number(lo.strip()), sdlc_md.id_number(hi.strip())):
        return None
    return (f"waiver scope {scope!r} names neither a unit nor an inclusive `<id>-<id>` range, "
            f"so it would cover no unit at all - a waiver that exempts nobody. Name the units "
            f"(e.g. `US0103-US0310`), or drop the scope tail to waive the stage outright")


def stage_waivers(root: Path | str) -> list[dict]:
    """Every ACCEPTED `rule:conformance:<stage>[:<scope>]` waiver, read once per run.

    Returns [{stage, scope, decision}]. A superseded or revisited waiver does not hold (that is
    `decisions.list_decisions`' own rule), and a subject naming something outside STAGES is not
    a waiver of this lane, so it is ignored here rather than guessed at.
    """
    stem = f"{decisions.WAIVER_PREFIX} {WAIVER_SUBJECT_STEM}"
    out: list[dict] = []
    for rec in decisions.list_decisions(root):
        if rec["status"] != "accepted":
            continue
        cell = rec["decision"].strip().lower()
        if not cell.startswith(stem):
            continue
        stage, _sep, scope = cell[len(stem):].partition(":")
        if stage in STAGES:
            out.append({"stage": stage, "scope": scope.strip(), "decision": rec["id"]})
    return out


def waived_stages(waivers: list[dict], rid: str, missing: list[str]) -> list[dict]:
    """The subset of `missing` this unit has a recorded waiver for, each naming its decision.
    Order follows `missing`, so the report reads in stage order however the log is written."""
    out: list[dict] = []
    for stage in missing:
        did = next((w["decision"] for w in waivers
                    if w["stage"] == stage and _scope_covers(w["scope"], rid)), None)
        if did:
            out.append({"stage": stage, "decision": did})
    return out


def _real(value: str | None) -> bool:
    """True when a line's fillable value has substance beyond a {{placeholder}}:
    a scaffold whose AC/Verify slots are still `{{...}}` is not yet specified. Punctuation
    or markdown left after stripping the placeholder is not substance (so `{{x}}.` is not
    real - this keeps conformance consistent with validate, which flags that line)."""
    residue = _PLACEHOLDER.sub("", value or "")
    return re.sub(r"[\s.,;:!?*_`>~\-]+", "", residue) != ""


def _ac_section(text: str) -> str:
    """The body under the story's `## Acceptance Criteria` heading, or ''."""
    out: list[str] = []
    in_ac = False
    for line in text.splitlines():
        if line.startswith("## "):
            in_ac = "acceptance criteria" in line.lower()
            continue
        if in_ac:
            out.append(line)
    return "\n".join(out)


def story_is_ungroomed(text: str) -> bool:
    """True when a story's Acceptance Criteria are a grooming placeholder rather than authored
    content.

    TWO SHAPES, not one. `refine` writes an explicit marker (`sdlc_md.UNGROOMED_AC_TOKEN`) today,
    but every story minted before that carries the bare `{{...}}` template scaffold instead. A
    count that knew only the marker reported ZERO ungroomed while 31 such stories sat in this
    workspace - confidently wrong in the safe direction, which is the failure mode this project
    ranks worst. The legacy shape is an AC section carrying a placeholder and NO authored
    criterion beside it; a groomed story that merely quotes `{{...}}` in its prose still has a
    real criterion, so it is not caught here.

    The count is what makes a refined backlog's outstanding grooming machine-visible: an operator
    sees how much a batch still owes before planning it, instead of meeting a full-batch refusal
    at plan time."""
    if sdlc_md.UNGROOMED_AC_TOKEN in text:
        return True
    section = _ac_section(text)
    if not _PLACEHOLDER.search(section):
        return False
    has_real_ac, _, _ = _ac_signals(text)
    return not has_real_ac


def unit_is_ungroomed(type_: str, text: str) -> tuple[bool, str]:
    """Whether a unit of ANY type still owes grooming, and in one word why. THE one definition.

    Three shapes, each with a different fix, so the reason is returned rather than folded into a
    bare boolean:

    - `no-criteria`   - no `## Acceptance Criteria` content at all. Asked of `validate._has_criteria`,
      the SAME predicate `transition` consults, so the planner and the deliverer cannot disagree
      about identical bytes - they did, and a batch was planned in which 21 of 58 points could
      not reach a terminal status.
    - `placeholder`   - the `refine` marker or the bare `{{...}}` scaffold, story-shaped.
    - `derived-only`  - every criterion is one `file_finding` wrote from the finding's own prose.
      This is the shape that reads like content and is not; it passed every check in the repo.

    Type-agnostic on purpose. The predecessor asked only about stories, on the reasoning that
    "a bug carries no user-story scaffold" - true of the scaffold, and false of the other two
    shapes, which is how nine bugs reached a plannable batch unjudgeable."""
    # SCOPED TO THE TYPES THE DELIVERER ASKS. `transition` demands criteria only where
    # `executes_verifiers` holds - story and bug - so applying the demand to every type made the
    # planner refuse what the deliverer admits, which is the same drift in the opposite
    # direction. It refused 57 of 57 RFCs and 114 of 207 epics on this tree, with a message
    # ("a terminal status will refuse it") that was false for all of them: `transition
    # CR0001 -> Complete` succeeds. The criteria question is asked of exactly the types that
    # answer for criteria.
    if sdlc_md.executes_verifiers(type_):
        try:
            import validate as _validate  # noqa: PLC0415 - deferred; one predicate, never a second
            has_criteria = _validate._has_criteria(text)
        except Exception:  # noqa: BLE001 - matches the deliverer's own construct at
            # `transition.py`: an unimportable validator leaves the demand unenforced rather than
            # failing every batch. It IS a fail-open, and it is the same fail-open on both sides,
            # which is the property that matters here - a guard the two ends disagree about is
            # worse than one they are both missing.
            has_criteria = True
        if not has_criteria:
            return True, "no-criteria"
    if story_is_ungroomed(text):
        return True, "placeholder"
    # NOT wrapped in a bare except. The first draft was, and the import inside it failed - the
    # leg was inert while every other test in the class passed, which is the shape this whole
    # unit exists to catch. An unimportable writer is a broken install, not a groomed batch.
    import file_finding as _ff  # noqa: PLC0415 - the writer owns the shape it writes
    if _ff.criteria_are_all_derived(text):
        return True, "derived-only"
    # THE FOURTH SHAPE: criteria nobody can execute. The three above ask whether a criterion was
    # WRITTEN; none asks whether it can be CHECKED, so a unit carrying authored prose and no
    # `- **Verify:**` line passed grooming, `sprint plan` reported it plannable, and
    # `_done_verify_gate` was inert precisely BECAUSE zero non-manual verifiers were declared -
    # the unit then reached a terminal status on a hand-stamped `Verification depth` with nothing
    # ever run. The shipped `verify_ac corpus-scan` counts 51 bug files in that state.
    #
    # `manual` is an accepted answer. The rule is "state how this is checked", not "everything
    # must be automatable" - a gate that refuses honest manual work is one the next operator
    # switches off.
    #
    # The VACUOUS case is answered first and deliberately. A rule phrased "every criterion
    # carries a verifier" is TRUE over an empty list, and 61 bug files have a criteria section
    # that parses to no blocks at all - the largest sub-population, and the one a per-criterion
    # rule waves through without ever being wrong.
    if sdlc_md.executes_verifiers(type_):
        try:
            import verify_ac as _va  # noqa: PLC0415 - deferred; the module that executes them
            blocks = _va.parse_story(text)
        except Exception:  # noqa: BLE001 - same fail-open as the criteria leg above, and for
            # the same reason: a guard the two ends disagree about is worse than one both miss.
            blocks = None
        if blocks is not None:
            if not blocks:
                return True, "no-verifier"
            # `verifier`, which is what `ACBlock` actually carries. The first draft read
            # `verify`, an attribute that does not exist, so `getattr(..., "")` returned empty
            # for EVERY block and the predicate refused verifier-bearing units too. Both control
            # rows caught it; neither target row could have, because a predicate that refuses
            # everything satisfies them all.
            if not any(str(getattr(b, "verifier", "") or "").strip() for b in blocks):
                return True, "no-verifier"
        # THE FIFTH SHAPE: a Verify line the runner cannot parse - an expression wrapped in
        # backticks, an unknown verb. It carries a verifier, so every leg above passed it, and
        # `verify_ac.py run` refuses it at build time as an invalid verifier, so the criterion
        # can never pass. Asked of the runner's own parser (`unparseable_verifiers`).
        if unparseable_verifiers(text):
            return True, "unparseable-verifier"
    return False, ""


def unparseable_verifiers(text: str) -> list[tuple[str, str]]:
    """`(criterion id, the runner's message)` for each Verify line in the criteria
    `verify_ac.py run` judges (`verify_ac.criteria_blocks`) that its parser refuses as an invalid
    verifier (`verify_ac.parse_refusal`), every line of a criterion, in order. Empty when every
    line parses, or when the runner's module cannot be imported or its criteria reader raises,
    the fail-open the verifier leg of `unit_is_ungroomed` already takes."""
    try:
        import verify_ac as _va  # noqa: PLC0415 - deferred; the module that executes them
        blocks = _va.criteria_blocks(text)
    except Exception:  # noqa: BLE001 - same fail-open as the verifier leg above
        return []
    return [(b.ac_id, refusal) for b in blocks for line in b.verifiers
            if (refusal := _va.parse_refusal(line))]


def _ac_signals(text: str) -> tuple[bool, bool, list[str]]:
    """Scan a story body once for the (specified, verifiable, verified-states) signals: whether
    it declares an AC, a Verify line, and the list of `- **Verified:**` states."""
    has_ac = has_verify = False
    in_ac = False
    verified_states: list[str] = []
    for line in text.splitlines():
        if line.startswith("## "):
            in_ac = "acceptance criteria" in line.lower()
            continue
        # The refine ungroomed-AC marker is an explicit placeholder, not authored content: it
        # must not read as a specified criterion. Skip it, so an ungroomed refined story stays
        # unspecified (and `story_is_ungroomed` counts it) rather than looking groomed.
        if in_ac and sdlc_md.UNGROOMED_AC_TOKEN in line:
            continue
        hm = sdlc_md.AC_HEADING_RE.match(line)
        bm_ac = sdlc_md.AC_BULLET_RE.match(line)
        if hm and _real(hm.group(2)):
            has_ac = True
        elif bm_ac and _real(bm_ac.group(2)):
            has_ac = True
        # A populated Acceptance Criteria section counts as "specified" even when the
        # ACs are prose bullets without an ACn id (house templates) - but a line whose
        # fillable value is only a {{placeholder}} does not count.
        elif in_ac and line.strip() and not line.startswith("#"):
            bm = _BULLET_VAL.match(line)
            if _real(bm.group(1) if bm else line):
                has_ac = True
        vm = sdlc_md.VERIFY_RE.match(line)
        if vm and _real(vm.group(2)):
            has_verify = True
        m = sdlc_md.VERIFIED_RE.match(line)
        if m:
            verified_states.append(m.group(2).lower())
    return has_ac, has_verify, verified_states


#: What `critiqued` owes when it is unmet, named rather than left to the composite. The per-unit
#: evidence and sign-off halves were retired with the two-role rule: one independent delivery
#: APPROVE decides a unit, and the operator signs once for the run at `sprint sign`.
HALF_VERDICT = "independent APPROVE verdict"
#: Named separately from HALF_VERDICT because the remedy is different in kind. A missing
#: verdict needs somebody to review; a light verdict on a high-band unit needs the SAME
#: reviewer to go deeper, and telling them "no independent APPROVE verdict" when one is
#: sitting in the log would send them to look for something that is already there.
HALF_TIER = "a review at the depth this unit's risk band demands"


#: How the census names a unit met on the repair-ledger licence (`verdict_half_ok`).
LICENCE = "the repair-ledger licence"
_DATED = re.compile(r"\d{4}-\d{2}-\d{2}")


def verdict_half_ok(root, rid, sprint_covers: bool, licensed: set | None = None) -> bool:
    """Whether the VERDICT half of `critiqued` is satisfied - THE one definition.

    Two ways, the same everywhere this question is asked: an independent (or grandfathered
    pre-gate) APPROVE, or no per-unit verdict at all but a batch review covering the unit. A
    standing REJECT satisfies neither: it is answered only by the rejecting reviewer's round-2
    APPROVE, which `verdict_for` then returns.

    A third way is history's alone. The census passes `licensed`, and a standing delivery REJECT
    dated before `critic.REPAIR_VERB_RETIRED` then meets the half, its unit added to the set: a
    repair row could still answer it, so a unit that reached Done over it passed the gate of its
    day. Keyed on the REJECT row's own date, never on the frozen repair ledger. The seal and the
    close pass nothing, so current work keeps the two exits (`critic.REJECT_EXITS`).

    Extracted because this file computed it TWICE - once in `critiqued_unmet` and once in the
    detailed form below - and the two answers drifted apart.
    """
    verdict = critic.verdict_for(root, rid)
    per_unit_ok = (bool(verdict) and verdict["verdict"] == critic.APPROVE
                   and (critic.is_independent(verdict) or critic.is_pre_gate(verdict)))
    if per_unit_ok:
        return tier_covers(root, rid, verdict)
    if (licensed is not None and verdict
            and str(verdict.get("verdict") or "").upper() == critic.REJECT
            and (dated := _DATED.match(str(verdict.get("date") or "").strip()))
            and dated.group(0) < critic.REPAIR_VERB_RETIRED):
        licensed.add(sdlc_md.norm_id(rid))
        return True
    return verdict is None and sprint_covers


def tier_covers(root, rid, verdict: dict | None) -> bool:
    """Does this verdict's review DEPTH match what the unit's risk band demands?

    This is what stops `critic brief --tier` being cosmetic. The flag has existed since the
    tiering was built and substituted one sentence into a prompt: never recorded, never read,
    never checked - so a reviewer could take the bounded pass on the riskiest unit in a batch
    and nothing downstream could tell. Deriving the tier and recording it buys nothing until
    something REFUSES on it, and this is that something.

    Three answers, and the direction of each is chosen rather than incidental:

      * no recorded tier -> COVERS. Every verdict written before the column exists is in this
        state, and applying the rule backwards would re-open every closed unit in the corpus
        for a fact nobody could have recorded.
      * a tier at least as deep as the band demands -> COVERS.
      * a `light` verdict on a unit the band tiers `full` -> DOES NOT cover, unless the band
        rose with no widening of the unit's own Affects (`_scope_not_widened`), or it is a
        repair's re-review that answers its reviewer's full REJECT (`_answers_full_reject`).

    A band that cannot be resolved demands `full`, so an unreadable unit fails towards
    demanding the deeper review rather than accepting the shallower one.
    """
    # ONE condition, stated positively: only a recorded `light` can fail. Every other value
    # covers, and that is deliberate rather than incidental - it is what makes the two spellings
    # of absent (`-` from the current writer, nothing at all from a row that predates the
    # column) and any future tier name all fail in the SAFE direction without a branch each.
    #
    # The first version guarded absence explicitly and one of those guards was unreachable. A
    # mutation pass found it: deleting it changed no behaviour, which is the definition of dead
    # code, and dead code beside a comment describing it as load-bearing is what this repository
    # files bugs about.
    depth = str((verdict or {}).get("tier") or "").strip().split(" ")[0]
    if not (depth == "light" and critic.tier_for(root, rid) == "full"):
        return True
    return _scope_not_widened(root, rid, verdict) or _answers_full_reject(root, rid, verdict)


def _answered_full_reject(root, rid, verdict: dict) -> dict | None:
    """The REJECT a light APPROVE answers, when the ledger's rows make it a repair's re-review
    of a full-tier round: the APPROVE's tier was derived, not chosen (`EXPLICIT_SUFFIX`); its
    reviewer's previous live row on the unit is a REJECT; that REJECT's tier cell opens with
    `full`, the band's tier here (so `full (explicit)` is full); and no finding of it is a
    `[regression]` (`critic.blocking_findings`). None otherwise. The reviewer is matched by
    `critic.answered_reject`, the authority's own reading. Read from the ledger's rows alone,
    never from the `.local` brief notes, so every clone answers alike."""
    if critic.EXPLICIT_SUFFIX.strip() in str(verdict.get("tier") or ""):
        return None
    previous = critic.answered_reject(root, rid, verdict)
    if (previous is None
            or str(previous.get("tier") or "").strip().split(" ")[0] != "full"):
        return None
    if any(f["origin"] == critic.ORIGIN_REGRESSION
           for f in critic.blocking_findings(str(previous.get("issues") or ""))):
        return None
    return previous


def _answers_full_reject(root, rid, verdict: dict) -> bool:
    """Whether a light APPROVE on a unit whose band tiers full covers as the re-review of a
    repair (`critic.repair_scope`): it answers its reviewer's full REJECT
    (`_answered_full_reject`), and every file the unit declares today was declared at the parent
    of the commit that recorded that REJECT's row (`critic.affects_when_recorded`). A file
    added after that commit is refused here, yet a repair that adds a file is still counted at
    light, its re-review brief carrying the added file whole in its diff: in drive's order the
    REJECT's row is committed with the APPROVE, after the repair, so the added file is
    already declared at that commit's parent (`_affects_at_head_if_committing`); with the
    REJECT's row committed first, `_scope_not_widened` counts the APPROVE once its own row is committed, reading the Affects
    at that commit's parent. The REJECT's row, not the
    APPROVE's, is read from history, so the count holds at `record` once the REJECT's row is
    committed; where git cannot place it (not yet committed, a shallow clone, no repository) it
    fails towards the deeper review."""
    reject = _answered_full_reject(root, rid, verdict)
    then = critic.affects_when_recorded(root, rid, reject) if reject else None
    if then is None and reject:
        then = _affects_at_head_if_committing(root, rid, reject)
    found = sdlc_md.find_by_id(Path(root), rid) if then is not None else None
    if not found:
        return False
    return set(sdlc_md.affects_files(sdlc_md.read_text_safe(found[0]))) <= set(then)


def _affects_at_head_if_committing(root, rid, reject: dict) -> list[str] | None:
    """The Affects `rid` declares at HEAD, the parent of the commit now being made, when that
    commit records `reject`'s row: a commit hook's own index (`critic._hook_index`) holds the
    ledger with the row's brief fingerprint and HEAD's ledger does not. Drive commits a REJECT's
    row together with the light APPROVE that answers it, so the row is in the commit, not yet in
    history. None outside a commit hook (`critic.py record` still waits on the paperwork
    commit), for a row with no fingerprint, and whenever git cannot say."""
    rootp, fp = Path(root), critic._brief_key(reject)
    index = critic._hook_index(rootp) if fp else None
    found = sdlc_md.find_by_id(rootp, rid) if index else None
    if not found:
        return None
    try:
        ledger = critic.verdicts_path(rootp).resolve().relative_to(rootp.resolve()).as_posix()
        unit = Path(found[0]).resolve().relative_to(rootp.resolve()).as_posix()
    except ValueError:
        return None
    staged = critic._git(rootp, "show", f":./{ledger}", index=index)
    head = critic._git(rootp, "show", f"HEAD:./{ledger}")
    declared = critic._git(rootp, "show", f"HEAD:./{unit}")
    if (staged is None or staged.returncode != 0 or fp.encode() not in staged.stdout
            or head is None or (head.returncode == 0 and fp.encode() in head.stdout)
            or declared is None or declared.returncode != 0):
        return None
    return sdlc_md.affects_files(declared.stdout.decode("utf-8", "replace"))


def repair_count_pending(root, rid, verdict: dict) -> str | None:
    """The REJECT a light APPROVE will count against once its row is committed, named as
    `<reviewer>'s REJECT of <unit> (<date>)`, or None. Only when the ledger's rows make the
    APPROVE a repair's re-review of a full round (`_answered_full_reject`), history cannot place
    that REJECT's row, and HEAD's ledger does not hold it (its brief fingerprint is absent from
    `git show HEAD:<ledger>`), as in drive's order, which commits a REJECT's row only with the
    APPROVE that answers it (the commit hook's count, `_affects_at_head_if_committing`, comes
    after `record`). A row HEAD's ledger holds (a shallow clone), a REJECT with no
    fingerprint, or no HEAD, is None; so is a unit that declares a file today that its own file
    at HEAD does not declare (or a unit file git cannot read there), since the commit hook
    judges the widening against HEAD's Affects and the paperwork commit does not make that file
    declared. Read by `critic.under_depth_notice` alone, so the census
    never pays for it."""
    reject = _answered_full_reject(root, rid, verdict)
    fp = critic._brief_key(reject) if reject else ""
    if not fp or critic.affects_when_recorded(root, rid, reject) is not None:
        return None
    rootp = Path(root)
    if not critic._head_commit(rootp):
        return None
    try:
        rel = critic.verdicts_path(rootp).resolve().relative_to(rootp.resolve()).as_posix()
    except ValueError:
        return None
    shown = critic._git(rootp, "show", f"HEAD:./{rel}")
    if shown is not None and shown.returncode == 0 and fp.encode() in shown.stdout:
        return None
    found = sdlc_md.find_by_id(rootp, rid)
    if not found:
        return None
    try:
        unit_rel = Path(found[0]).resolve().relative_to(rootp.resolve()).as_posix()
        at_head = critic._rev_blob(rootp, "HEAD", unit_rel)
    except (ValueError, critic._GitUnreadable):
        return None
    if at_head is None or not (set(sdlc_md.affects_files(sdlc_md.read_text_safe(found[0])))
                               <= set(sdlc_md.affects_files(at_head.decode("utf-8", "replace")))):
        return None
    return f"{reject.get('reviewer')}'s REJECT of {sdlc_md.norm_id(rid)} ({reject.get('date')})"


def _scope_not_widened(root, rid, verdict: dict) -> bool:
    """Whether a light APPROVE still covers a unit whose band now tiers `full`.

    True when the tier was derived, not chosen, and every file the unit declares today was
    declared at the parent of the commit that recorded the verdict: another unit's later edit
    to a shared file moves the band of a unit that did nothing. False when the unit's own
    Affects gained a file, in that commit or since, for an explicit `light`, and whenever git
    cannot name that commit or the unit file at its parent, as in a shallow clone, which fails
    towards the deeper review. Only a unit that reaches this pays the git calls.
    """
    if critic.EXPLICIT_SUFFIX.strip() in str(verdict.get("tier") or ""):
        return False
    then = critic.affects_when_recorded(root, rid, verdict)
    found = sdlc_md.find_by_id(Path(root), rid) if then is not None else None
    if not found:
        return False
    return set(sdlc_md.affects_files(sdlc_md.read_text_safe(found[0]))) <= set(then)


def repair_stays_light(root, rid, since: str) -> bool:
    """Whether a repair's re-review may be briefed at the light tier: the unit's band is not
    full, or every file it declares today was declared at `since`, the commit its full-tier
    REJECT's brief was cut at. The brief's reading of the same widening rule
    `_answers_full_reject` applies to a recorded light APPROVE, so the depth a repair is briefed
    at is the depth `tier_covers` will count. Git that cannot say fails towards full."""
    if critic.tier_for(root, rid) != "full":
        return True
    found = sdlc_md.find_by_id(Path(root), rid)
    if not found or not since:
        return False
    try:
        blob = critic._rev_blob(Path(root), since,  # noqa: SLF001 - the one blob reader
                                found[0].resolve().relative_to(Path(root).resolve()).as_posix())
    except (ValueError, critic._GitUnreadable):  # noqa: SLF001
        return False
    if blob is None:
        return False
    then = sdlc_md.affects_files(blob.decode("utf-8", "replace"))
    return set(sdlc_md.affects_files(sdlc_md.read_text_safe(found[0]))) <= set(then)


def depth_owed(root, rid) -> bool:
    """Whether `rid`'s latest verdict is an independent APPROVE owing only review depth, the
    one reading `critiqued_unmet` makes (`HALF_TIER`): `lane accept` holds such a unit. Not a
    repair's light re-review that will count once its full REJECT's row is committed
    (`repair_count_pending`), the reading `critic.under_depth_notice` makes too, so the hold and
    the notice cannot disagree: no deeper review is owed there, and one that declares a file
    HEAD's unit file does not is held for it."""
    if critiqued_unmet(root, rid) != [HALF_TIER]:
        return False
    verdict = critic.verdict_for(root, rid)
    return not (verdict and repair_count_pending(root, rid, verdict))


def _owed_half(root, rid) -> str:
    """WHICH half an unmet `critiqued` owes, so the remedy fits: HALF_TIER for an independent
    (or grandfathered) APPROVE that fails only on depth, else HALF_VERDICT. The one reading for
    `critiqued_unmet` and the census."""
    verdict = critic.verdict_for(root, rid)
    approve_but_shallow = (bool(verdict) and verdict["verdict"] == critic.APPROVE
                           and (critic.is_independent(verdict) or critic.is_pre_gate(verdict))
                           and not tier_covers(root, rid, verdict))
    return HALF_TIER if approve_but_shallow else HALF_VERDICT


#: The frozen sprint-review index of the census running now, or None outside one: the root it was
#: armed for and, once first asked, each covered unit's latest covering row.
#: `critic.sprint_review_for` reads and parses the whole ledger on every call, and the census asks
#: once per Done unit, 845 times on this repository.
_SPRINT_INDEX: dict | None = None


def _sprint_review_for(root, rid):
    """`critic.sprint_review_for(root, rid)`, answered from the census's index while one is armed
    for this root. The index is built on the first ask, as `sprint_review_for` reads the ledger:
    `critic.sprint_reviews` in ledger order, each row recorded against every unit it covers
    (`critic._covered_ids`), so a later covering row replaces an earlier one."""
    memo = _SPRINT_INDEX
    if memo is None or memo["root"] != str(Path(root).resolve()):
        return critic.sprint_review_for(root, rid)
    if memo["rows"] is None:
        rows: dict = {}
        for row in critic.sprint_reviews(root):
            for unit in critic._covered_ids(row):
                rows[unit] = row
        memo["rows"] = rows
    return memo["rows"].get(sdlc_md.norm_id(rid))


def _with_sprint_index(census):
    """Arm `_SPRINT_INDEX` for the root of one `census` call and disarm it when the call returns
    or raises. A census called inside another keeps the outer one's index."""
    @functools.wraps(census)
    def run(repo_root, *args, **kwargs):
        global _SPRINT_INDEX  # noqa: PLW0603 - the index IS module state; the call is its scope
        if _SPRINT_INDEX is not None:
            return census(repo_root, *args, **kwargs)
        _SPRINT_INDEX = {"root": str(Path(repo_root).resolve()), "rows": None}
        try:
            return census(repo_root, *args, **kwargs)
        finally:
            _SPRINT_INDEX = None
    return run


def critiqued_unmet(root, rid, critic_required: bool = True) -> list[str]:
    """What `critiqued` still owes for `rid`, in this module's own vocabulary: nothing, the
    independent APPROVE, or a review at the depth the unit's risk band demands."""
    sprint_covers = critic.sprint_covers_independently(root, rid, _sprint_review_for(root, rid))
    verdict_ok = verdict_half_ok(root, rid, sprint_covers)
    return [_owed_half(root, rid)] if critic_required and not verdict_ok else []


def _done_stages(root, rid, verified_states, no_index, drift_ids, doc_ok,
                 critic_required=True, dead_stamps=0, licensed: set | None = None) -> tuple:
    """The four Done-only conformance stages (verified, reconciled, critiqued, documented),
    plus what `critiqued` still owes. `critiqued` is the independent APPROVE while
    `critic_required`; a story DoD without `review.critic-approve` downgrades it to human
    judgement. `licensed` is `verdict_half_ok`'s, passed by the census.
    """
    # A stamp is evidence only while the thing it points at still exists. `dead_stamps`
    # counts ACs recorded green whose verifier now selects NOTHING - a `-k` pattern matching
    # no test, or a node address whose class is gone. One such stamp read green for two days
    # while the test it named did not exist, because freshness compares the AC TEXT and the
    # text had not changed. A green resting on a dead pointer is not verification.
    verified = (bool(verified_states)
                and all(v in ("yes", "manual") for v in verified_states)
                and dead_stamps == 0)
    reconciled = (not no_index) and sdlc_md.norm_id(rid) not in drift_ids
    # A frozen sprint-level review (dated before `critic.REPAIR_VERB_RETIRED`, the licence
    # `critic.sprint_reviews` applies) covers every unit in its range at once. It satisfies
    # `critiqued` for a unit that had no INDIVIDUAL verdict - but never overrides a per-unit
    # REJECT, which is answered per unit. No verb writes the ledger now.
    sprint_rev = _sprint_review_for(root, rid)
    sprint_covers = critic.sprint_covers_independently(root, rid, sprint_rev)
    # The verdict half: an APPROVE AND proven author != reviewer independence - a
    # self-review (or a verdict with no recorded author) never clears the Done gate. The floor
    # holds for generic workers too. Units closed before the gate (the visible PRE_GATE marker,
    # under the prior risk-scaled policy) are grandfathered; the gate applies to all new work.
    # THE shared definition - see `verdict_half_ok`. A batch-level APPROVE never papers over a
    # per-unit REJECT; only the rejecting reviewer's round-2 APPROVE answers one.
    critiqued = (verdict_half_ok(root, rid, sprint_covers, licensed)
                 if critic_required else True)
    unmet = [] if critiqued else [_owed_half(root, rid)]
    return verified, reconciled, critiqued, doc_ok, unmet


def changed_story_ids(root: Path) -> set[str] | None:
    """Normalised ids of the story files this working tree has changed against HEAD.

    None when the git probe cannot answer - UNKNOWN, never "none changed". The caller judges
    the whole workspace on None, because a scope built from an unanswered probe would judge
    nothing and print a clean count over an unexamined tree.
    """
    import gate  # the family's one git changed-file idiom; a second copy would drift from it
    names = gate.changed_paths(str(root))
    if names is None:
        return None
    if not names:
        # AN EMPTY DIFF IS NOT AN EMPTY SCOPE. A clean checkout - CI, a deploy preflight, a close
        # preflight - has nothing changed, so there is nothing to narrow TO; scoping there judged
        # ZERO units and printed PASS over an unexamined workspace. Measured: a story committed
        # with `Status: Bananas`, tree clean, `gate.py --root .` -> gate: PASS, where the same
        # tree failed before scoping existed. Nothing to scope means judge everything, exactly as
        # an unanswerable probe does.
        return None
    rel, _prefix = sdlc_md.ARTIFACT_TYPES["story"]
    base = (Path(root) / rel).resolve()
    out: set[str] = set()
    for name in names:
        path = (Path(root) / name).resolve()
        if path.parent != base or path.name == "_index.md":
            continue
        rid = sdlc_md.extract_record_id(path.stem)
        if rid:
            out.add(sdlc_md.norm_id(rid))
    return out


@_with_sprint_index
def detect_conformance(repo_root: Path | str, changed: bool = False,
                       scope_ids: "set[str] | None" = None) -> dict:
    """Per-story lifecycle conformance.

    Returns {"units": [{id, type, status, stages, conformant, missing}],
    "summary": {total, conformant, nonconformant}}. A story is conformant when
    every required stage for its status is present.

    `changed` narrows the PER-UNIT ledger to the stories this working tree touched: a unit
    outside the diff is still reported, with everything cheap about it still judged, but it is
    not charged to the `nonconformant` count that decides the exit code. The narrowing stops
    there. Repo-global stages are computed over the whole tree and still counted under
    `global_failures`, so scoping cannot become a way to hide one, and a git probe that cannot
    answer falls back to judging everything rather than to an empty scope.
    """
    root = Path(repo_root)
    changed_ids = changed_story_ids(root) if changed else None
    degraded = bool(changed) and changed_ids is None
    # An explicit batch scope (the sprint close passes the run's own units) narrows the per-unit
    # ledger to exactly those ids, TAKING PRECEDENCE over the diff scope: a clean tree has no diff
    # to narrow to, so the close needs the batch to say which units it OWNS rather than judging the
    # whole workspace and blocking on a different author's debt. An EMPTY scope charges nothing
    # per-unit - it is not "judge everything" (that is what an unanswerable probe means, above) -
    # so a bug-only batch owns no story unit. The repo-global stages stay at full strength either
    # way, so scoping can never hide a repo-wide failure.
    narrow = ({sdlc_md.norm_id(x) for x in scope_ids} if scope_ids is not None else changed_ids)
    vocab = sdlc_md.status_vocab("story", root)
    # Adoption cutoff: a project that turns the gate on partway can set
    # `conformance.adopt_after: US0360` (or the bare `360`, or on schema v3 an id such as
    # `BG-01KX95QP`; a v3 id is refused before schema v3) in .config.yaml so units up to and including that id are exempt (reported,
    # not judged) - the discipline applies forward, not retroactively. parse_cutoff accepts every
    # spelling and raises loud on a typo rather than silently dropping the cutoff.
    import validate as _validate  # noqa: PLC0415 - deferred; the one reader of the cutoff
    cutoff_num = _validate.adopt_after_cutoff(root)
    # The story-level Definition of Done, when the project declares one, decides whether the
    # review stage is REQUIRED: a DoD without `review.critic-approve` downgrades the critic
    # stage to human judgement (reported per unit, never silent).
    story_dod = sdlc_md.dor_dod_level_checks(root, "done", "story")
    critic_required = story_dod is None or "review.critic-approve" in story_dod
    dod_downgrades = [] if critic_required else ["review.critic-approve"]
    # A story is "reconciled" only if its index row matches and exists: a drifted
    # status (status-mismatch) or a story absent from the index (missing-row) both
    # fail it, and a missing index file fails every story.
    _drift = reconcile.detect_type("story", root)["drift"]
    _no_index = any(d["kind"] == "missing-index" for d in _drift)
    drift_ids = {sdlc_md.norm_id(d["id"]) for d in _drift
                 if d.get("id") and d["kind"] in ("status-mismatch", "missing-row")}
    # Repo-global doc-coverage - the `documented` stage, like `reconciled`.
    _doc = doc_coverage.check(root)
    _doc_ok = _doc["ok"]
    # The stages whose failure is a property of the REPOSITORY, not of any one unit. Each is
    # reported once, with its own remedy, instead of being charged to every judged unit.
    globals_: list[dict] = []
    if not _doc_ok:
        # NAME the undocumented items. The finding already carries them, so telling the
        # operator to go and run `doc_coverage.py` to learn what this run had in hand was a
        # source dive charged for information the check had already computed.
        gaps = [f["name"] for f in _doc["findings"] if f["blocking"]]
        globals_.append({
            "stage": "documented",
            "reason": f"doc-coverage reports {len(gaps)} undocumented item(s): {_elide(gaps)}",
            "remedy": "catalogue each named item (a command in `help/help.md`, a script in "
                      "`reference-scripts*.md`); `doc_coverage.py --format json` gives the "
                      "full detail per finding",
        })
    if _no_index:
        globals_.append({
            "stage": "reconciled",
            "reason": "the story index is missing",
            "remedy": "run `reconcile.py apply` to rebuild the index from the file census",
        })
    global_failed = {g["stage"] for g in globals_}
    # The recorded waivers, read ONCE for the run. A rule the project waived through the
    # sanctioned path is not a finding: the lane's own remedy text recommends a waiver, so a
    # waiver that cleared nothing made the gate recommend a no-op. Independent of the diff
    # scope, because a close runs on a clean tree and that is exactly when it is needed.
    waivers = stage_waivers(root)
    # Read once per run, from the vocabulary as it stands now: a story retired unbuilt owes no
    # criteria stages, whatever its grooming shape.
    retired = retired_story_statuses()
    units: list[dict] = []
    ok = 0
    #: Done units whose `critiqued` stage was met on the repair-ledger licence (`verdict_half_ok`).
    licensed: set[str] = set()
    #: Units whose stamped verifiers name files this tree does not hold - reported in
    #: their own bucket rather than counted as debt, because the remedies are opposite.
    unevaluable: list[dict] = []
    for path in sdlc_md.artifact_files("story", root):
        text = path.read_text(encoding="utf-8")
        rid = sdlc_md.extract_record_id(path.stem) or path.stem
        status = sdlc_md.canonical_status(sdlc_md.extract_field(text, "Status"), vocab) or "Unknown"
        decomposed = sdlc_md.extract_field(text, "Epic") is not None
        has_ac, has_verify, verified_states = _ac_signals(text)
        scoped_out = narrow is not None and sdlc_md.norm_id(rid) not in narrow
        verified = reconciled = critiqued = documented = promoted = None
        critiqued_missing: list[str] = []
        if status == "Done" and scoped_out:
            # Outside the diff: judge only what is already computed or free to derive. The
            # repo-global stages MUST still be judged here - they are what a global failure is
            # attributed from, and skipping them would make a scoped run drop the very
            # repo-wide finding that has to survive the narrowing.
            reconciled = (not _no_index) and sdlc_md.norm_id(rid) not in drift_ids
            documented = _doc_ok
        elif status == "Done":
            # UNEVALUABLE is counted apart from DEAD. A stamp whose test file is not in this
            # tree cannot be judged here; scoring it as debt made the conformance figure a
            # function of tree completeness rather than of the corpus.
            # UNEVALUABLE is SUBTRACTED from DEAD rather than distinguished upstream.
            # `selector_resolves` reports both as unresolvable and must keep doing so: the write
            # guard depends on a mistyped path being refused, and revert-check on a dead pointer
            # being named. Conformance is the only caller that needs them apart, so the
            # subtraction is here, where the need is.
            unevaluable_here = verify_ac.unevaluable_stamps(path, root) if verify_ac else []
            _absent = {u["ac"] for u in unevaluable_here}
            dead = (len([s for s in verify_ac.unresolvable_stamps(path, root)
                         if s["ac"] not in _absent]) if verify_ac else 0)
            if unevaluable_here:
                unevaluable.append({"id": rid, "acs": [u["ac"] for u in unevaluable_here],
                                    "missing": sorted({u["missing"] for u in unevaluable_here})})
            verified, reconciled, critiqued, documented, critiqued_missing = _done_stages(
                root, rid, verified_states, _no_index, drift_ids, _doc_ok,
                critic_required=critic_required, dead_stamps=dead, licensed=licensed)
            if sdlc_md.norm_id(rid) in licensed and waived_stages(waivers, rid, ["critiqued"]):
                # A recorded waiver is the older, named answer and keeps its attribution: the
                # licence answers only what nothing else does.
                licensed.discard(sdlc_md.norm_id(rid))
                critiqued = False
        if status == "Done":
            # The backstop to the transition gate. That gate guards the tool path; a
            # hand-edited `Status: Done` walks round it, and the story is then Done without
            # the sections the tier deferred. Same doubling the AC-verify gate already has
            # (transition refuses it; `verified` re-checks it here).
            #
            # Shares ONE authority with the gate (lib.tiers), so the two cannot disagree: an
            # unknown tier fails closed, a `full` claim is checked against the sections rather
            # than believed, and an unstamped story - every artefact predating the tier - is
            # promoted by definition unless the project sets quality.require_full_sections.
            promoted = tiers.promotion_deficit(
                text, "story", strict=tiers.require_full_sections(root)) is None
        stages = {
            "decomposed": decomposed,
            "specified": has_ac,
            "verifiable": has_verify,
            "verified": verified,
            "reconciled": reconciled,
            "critiqued": critiqued,
            "documented": documented,
            "promoted": promoted,
        }
        # `decomposed` is required of every story; `specified` + `verifiable` are the
        # Definition-of-Ready bar, so an ungroomed story (Proposed/Draft - a fresh refine output
        # whose ACs are still placeholders) is conformant on `decomposed` alone. The AC stages
        # apply once it is Ready or beyond, so a large refined backlog does not read as
        # non-conformant before it is groomed. A story retired unbuilt (Superseded, Won't
        # Implement) is held to the same `decomposed`-only bar: the exemption turns on the
        # status, not on whether it happened to be groomed before it was retired.
        required = ["decomposed"]
        if status not in _PRE_GROOMED_STORY_STATUS and status not in retired:
            required += ["specified", "verifiable"]
        if status == "Done":
            required += list(DONE_STAGES)
            if not critic_required:
                required.remove("critiqued")
        if scoped_out:
            # A stage this run did not examine cannot be required of the unit: requiring it
            # would report an untouched unit as missing a stage nobody looked at, which is the
            # mirror image of the failure the scope exists to avoid.
            required = [s for s in required if s not in UNJUDGED_WHEN_SCOPED]
        exempt = sdlc_md.cutoff_exempts(rid, cutoff_num)
        all_missing = [] if exempt else [s for s in required if not stages[s]]
        # A waived stage is REPORTED as waived, naming the decision, and is not charged as a
        # fault. Applied before the global/per-unit split, so waiving a repo-wide stage clears
        # it the same way; an exempt unit has nothing to waive.
        waived = waived_stages(waivers, rid, all_missing)
        if waived:
            done_by = {w["stage"] for w in waived}
            all_missing = [s for s in all_missing if s not in done_by]
        # A repo-GLOBAL failure is one fact about the repository, not a defect in each unit.
        # Fanned per unit it reads as "118 broken units" when it is one uncatalogued command,
        # burying every genuine per-unit finding in the noise. Attribute it once (see
        # `globals` below) and keep it out of the unit's own ledger.
        # exempt units are not judged, so a global condition costs them nothing
        missing_global = [] if exempt else [s for s in all_missing if s in global_failed]
        missing = [s for s in all_missing if s not in global_failed]
        conformant = not missing
        ok += int(conformant and not exempt and not scoped_out)
        units.append({
            "id": rid,
            "type": "story",
            "status": status,
            "stages": stages,
            "exempt": exempt,
            # Outside this run's diff: reported in full, but advisory - its faults are not
            # charged to the count that decides the exit code. False on a whole-workspace run.
            "scoped_out": scoped_out,
            "conformant": conformant,
            # Machine-visible grooming debt: a refined story whose ACs are still the placeholder
            # marker, so an operator can count how much a refined backlog owes before planning it.
            "ungroomed": story_is_ungroomed(text),
            "missing": missing,
            # The stages a recorded decision waived, each naming the decision that waived it -
            # so waived debt reads as waived-and-attributable, never as silently absent.
            "waived": waived,
            # `critiqued` met on the repair-ledger licence rather than on a verdict: history,
            # counted apart like a waiver so it is never read as a review.
            "licensed": sdlc_md.norm_id(rid) in licensed,
            # What `critiqued` owes. Empty when the stage is satisfied, not required, or not
            # judged - so a reader never has to infer it from the composite.
            "critiqued_missing": critiqued_missing if "critiqued" in missing else [],
            "missing_global": missing_global,
            "downgraded": dod_downgrades if status == "Done" else [],
        })
    units.sort(key=lambda u: u["id"])
    # A repo-wide condition is only a FAILURE if it actually cost a judged unit its
    # conformance. Reporting one that affects nobody (a missing index in a repo with no Done
    # stories) would newly fail checks that legitimately passed before - attributing a
    # failure differently must not invent one.
    globals_ = [g for g in globals_
                if any(g["stage"] in u["missing_global"] for u in units)]
    total = len(units)
    exempt_n = sum(1 for u in units if u["exempt"])
    # Only a JUDGED unit's fault decides the exit code. A unit outside the diff is counted
    # separately as `advisory` so the two numbers can never be confused for one another.
    nonconformant = sum(1 for u in units if not u["conformant"] and not u["scoped_out"])
    advisory_n = sum(1 for u in units if not u["conformant"] and u["scoped_out"])
    judged_n = sum(1 for u in units if not u["scoped_out"])
    # Grooming DEBT, not the placeholder shape: a story retired unbuilt still carries the shape
    # but owes no grooming, so it is left out of the count and the nudge that reads it.
    ungroomed_n = sum(1 for u in units if u["ungroomed"] and u["status"] not in retired)
    # Units carrying at least one waived stage. Counted separately from `conformant`, so
    # waived debt is never invisible: the lane passes it and still says how much it passed.
    waived_n = sum(1 for u in units if u["waived"])
    # Waivers no judged unit carries. This lane's units are STORIES, so a waiver scoped to a
    # bug or a change request - or to nothing that resolves - produced no report line at all
    # and sat silently in force, which is exactly the outcome the report exists to prevent.
    attributed = {(w["stage"], w["decision"]) for u in units for w in (u["waived"] or [])}
    waivers_unattributed = [w for w in waivers
                            if (w["stage"], w["decision"]) not in attributed]
    return {
        "generated_at": sdlc_md.now_iso8601(),
        "units": units,
        # Units this tree could not EVALUATE, kept out of the non-conformant count and named
        # in their own bucket. Always present, like `scope`, so a reader never has to infer
        # from the numbers whether they are looking at debt or at an incomplete checkout.
        "unevaluable": unevaluable,
        "waivers_unattributed": waivers_unattributed,
        # Repo-wide failures, listed once. The gate counts these alongside per-unit
        # non-conformance, so attributing them once REPORTS better without enforcing less.
        "globals": globals_,
        # What this run narrowed itself to, and what it therefore did not judge. Always
        # present, so a reader never has to infer the scope from the numbers.
        "scope": {
            "changed": bool(changed),
            "degraded": degraded,
            "scoped_out_ids": [u["id"] for u in units if u["scoped_out"]],
            # The debt this run carried without judging - the scoped-out units that actually
            # have a fault, not every unit outside the diff. Same word, same meaning, as
            # `summary.advisory`: a report that spent one term on two counts would mislead.
            "advisory_ids": [u["id"] for u in units
                             if u["scoped_out"] and not u["conformant"]],
            "unjudged_stages": list(UNJUDGED_WHEN_SCOPED) if narrow is not None else [],
        },
        "summary": {"total": total, "conformant": ok,
                    "nonconformant": nonconformant, "exempt": exempt_n,
                    # The units this run actually judged, and the untouched ones it reported
                    # without charging - a scoped PASS is readable only alongside these two.
                    "judged": judged_n, "advisory": advisory_n,
                    # The refined backlog's outstanding grooming, countable rather than met at
                    # plan time: how many stories still carry the ungroomed-AC placeholder.
                    "ungroomed": ungroomed_n,
                    # Debt this lane passed on a recorded decision rather than on evidence.
                    "waived": waived_n,
                    # ...and debt it passed on the repair-ledger licence (`verdict_half_ok`).
                    "licensed": sum(1 for u in units if u["licensed"]),
                    "waived_unattributed": len(waivers_unattributed),
                    "global_failures": len(globals_)},
    }


# The two mechanisms that legitimately resolve a conformance failure, named inline at the
# gate so an operator does not have to already know they exist. Not the remediation
# per-stage hints (those are per-unit); these are the two whole-batch levers.
REMEDY_CUTOFF = ("set `conformance.adopt_after` in sdlc-studio/.config.yaml to grandfather "
                 "pre-adoption ids forward-only (accepts a bare id `103`, a prefixed `US0103`, "
                 "or on schema v3 an id such as `BG-01KX95QP`; ids <= it are exempt, and under "
                 "a v3 cutoff ids minted in an earlier timestamp bucket and the cutoff itself)")
REMEDY_BACKFILL = ("run `verify_ac` and back-annotate `- **Verified:**` to clear the "
                   "per-unit debt")


def _bulk_missed(result: dict) -> list[str]:
    """Stages that the bulk of judged units miss - the signal that this is an unadopted
    discipline / template shape (forward-only debt), not per-unit regressions. Mirrors the
    note in cmd_check so the gate and the CLI agree."""
    s = result["summary"]
    # Over the units this run JUDGED, so a diff-scoped run's shape is read against its own
    # denominator rather than against a whole workspace it did not examine.
    judged = s.get("judged", s["total"]) - s.get("exempt", 0)
    tally: dict[str, int] = {}
    for u in result["units"]:
        if not u["conformant"] and not u.get("scoped_out"):
            for m in u["missing"]:
                tally[m] = tally.get(m, 0) + 1
    return sorted(k for k, c in tally.items() if judged >= 3 and c >= 0.8 * judged)


def missing_detail(unit: dict) -> str:
    """A unit's missing stages on one line, with `critiqued` expanded to what it owes - the
    remedy for a missing review differs from the one for a review at the wrong depth."""
    halves = unit.get("critiqued_missing") or []
    return ", ".join(f"critiqued ({', '.join(halves)})" if m == "critiqued" and halves else m
                     for m in unit["missing"])


def _elide(ids: list[str], limit: int = 3) -> str:
    """First `limit` ids then a count of the rest: a lane line stays readable without hiding
    how many it did not print."""
    return ", ".join(ids[:limit]) + (f", +{len(ids) - limit} more" if len(ids) > limit else "")


def scope_detail(result: dict) -> str:
    """What a diff-scoped run narrowed itself to, in one clause - empty on a whole-workspace
    run. A scoped verdict is only readable next to what it did NOT judge, so this names the
    denominator, the advisory units by id, the stages left unexamined, and the command that
    judges everything. A degraded probe says so and judges the whole workspace anyway."""
    scope = result.get("scope") or {}
    if not scope.get("changed"):
        return ""
    s = result["summary"]
    if scope.get("degraded"):
        return ("scope: there was no diff to scope to (a clean tree, or the git probe could not answer), so the WHOLE workspace "
                f"was judged ({s['judged']} unit(s))")
    out = f"scope: {s['judged']} of {s['total']} unit(s) judged (this diff)"
    untouched = scope.get("scoped_out_ids") or []
    ids = scope.get("advisory_ids") or []
    if untouched:
        out += f"; {len(untouched)} outside it not judged here"
        if ids:
            out += f", {len(ids)} of them carrying an advisory fault ({_elide(ids)})"
        out += f"; {', '.join(scope.get('unjudged_stages') or [])} not judged for those"
    return out + "; `--release` judges the whole workspace"


def remedy_detail(result: dict) -> str:
    """Gate-facing one-liner for a conformance failure: the bare count PLUS the two remedies
    (the adopt_after cutoff and the verify_ac backfill), and whether the shape reads as
    pre-existing unadopted-discipline debt (forward-only) rather than a fresh regression.
    Returns just the count when nothing is non-conformant."""
    n = result["summary"]["nonconformant"]
    # A repo-global failure is stated once, as itself. Before this, one uncatalogued command
    # rendered as "N non-conformant unit(s)" across the whole repo - a true count of a
    # misleading thing, which buried every genuine per-unit finding.
    gl = "; ".join(f"{g['stage']} (repo-wide): {g['reason']} - {g['remedy']}"
                   for g in result.get("globals", []))
    # The scope rides on the PASSING line too: a green count over a narrowed run must say how
    # narrow it was, or the narrowing becomes a silent way to report less than was checked.
    sc = scope_detail(result)
    # Debt this lane passed on a RECORDED DECISION rather than on evidence, said on the passing
    # line too. A gate that silently swallows a waiver is the mirror of a gate that cannot see
    # one: both leave an operator reading a number that does not mean what it says.
    wv = result["summary"].get("waived") or 0
    tail = ((f". Repo-wide: {gl}" if gl else "")
            + (f". {wv} unit(s) passed on a recorded waiver (sdlc-studio/decisions.md)"
               if wv else "")
            + (f". {sc}" if sc else ""))
    if not n:
        return f"{n} non-conformant unit(s)" + tail
    bulk = _bulk_missed(result)
    if bulk:
        nature = (f"most miss {', '.join(bulk)} - likely unadopted-discipline debt "
                  "(pre-existing, forward-only), not a regression from this change")
    else:
        nature = "scattered per-unit gaps - check whether this change regressed them"
    # Same aiming rule as the CLI: the backfill lever is named only when the stage it clears
    # is one of the stages actually missing, so the gate line cannot point at the wrong gate.
    misses_verified = any("verified" in u["missing"] for u in result["units"]
                          if not u["conformant"] and not u.get("scoped_out"))
    remedies = REMEDY_CUTOFF + (f"; or {REMEDY_BACKFILL}" if misses_verified else "")
    base = f"{n} non-conformant unit(s): {nature}. Remedies: {remedies}"
    return base + tail


def cmd_check(args: argparse.Namespace) -> int:
    """Run the conformance check; exit non-zero if any unit is non-conformant."""
    result = detect_conformance(sdlc_md.resolve_root(args), changed=getattr(args, "changed", False))
    if args.format == "json":
        print(json.dumps(result, indent=2))
    else:
        s = result["summary"]
        extra = f", {s['exempt']} exempt (pre-adoption)" if s.get("exempt") else ""
        print(f"conformance: {s['conformant']}/{s['total']} conformant, {s['nonconformant']} not{extra}"
              " (story-scoped: a bug/CR tranche relies on the critic + gate)")
        # BEFORE any verdict is read, and for the same reason `scope_detail` is: a figure whose
        # meaning depends on what the tree happened to contain must say so, or the reader takes
        # an incomplete checkout for debt. The remedies the summary goes on to suggest -
        # backfill, a cutoff - are correct advice for debt and useless for a partial tree.
        un = result.get("unevaluable") or []
        if un:
            files = sorted({m for row in un for m in row.get("missing", [])})
            shown = ", ".join(files[:3]) + (f" (+{len(files) - 3} more)" if len(files) > 3 else "")
            print(f"  NOT EVALUABLE HERE: {len(un)} unit(s) carry stamped criteria whose test "
                  f"files this tree does not hold, so they are neither conformant nor debt - "
                  f"absent: {shown}")
        # What the run narrowed itself to, said before any verdict is read - never inferred.
        sc = scope_detail(result)
        if sc:
            print(f"  {sc}")
        if s.get("ungroomed"):
            print(f"  {s['ungroomed']} story(ies) still carry the refine ungroomed-AC placeholder "
                  "- groom them (author real ACs and a Verify line) before planning to Done")
        # Repo-wide failures first, once each, with the count of units they would otherwise
        # have been charged to - so the operator sees "one doc gap", not "118 broken units".
        for g in result.get("globals", []):
            affected = sum(1 for u in result["units"] if g["stage"] in u.get("missing_global", []))
            print(f"  REPO-WIDE {g['stage']}: {g['reason']} "
                  f"(would otherwise report against {affected} unit(s))")
            print(f"    fix: {g['remedy']}")
        downgrades = next((u["downgraded"] for u in result["units"]
                           if u.get("downgraded")), [])
        if downgrades:
            print(f"  downgraded to human-judged by definition-of-done.md (tag removed): "
                  f"{', '.join(downgrades)}")
        # Waived debt, named with the decision that waived it. Printed BEFORE the findings and
        # never folded into them: an operator reading a clean lane must still see what the lane
        # passed on a decision rather than on evidence, and be able to go and read that decision.
        # Grouped by (stage, decision) with the ids elided, because one inherited cohort is one
        # fact - printed per unit it buries the findings it sits above.
        waived_groups: dict[tuple, list[str]] = {}
        for u in result["units"]:
            for w in u.get("waived", []):
                waived_groups.setdefault((w["stage"], w["decision"]), []).append(u["id"])
        for (stage, did), ids in sorted(waived_groups.items()):
            print(f"  WAIVED {stage}: {len(ids)} unit(s) by {did} "
                  f"({_elide(ids)}) - see sdlc-studio/decisions.md")
        lic = [u["id"] for u in result["units"] if u.get("licensed")]
        if lic:
            print(f"  LICENSED critiqued: {len(lic)} unit(s) passed on {LICENCE}, a delivery "
                  f"REJECT dated before {critic.REPAIR_VERB_RETIRED} (`critic.py repair` could "
                  f"still answer it) ({_elide(lic)})")
        # A waiver this lane's units do not carry is still IN FORCE. The per-unit report above
        # is built from stories, so a waiver scoped to a bug or a change request - or one whose
        # scope resolves to nothing at all - produced no line, and a rule the project waived sat
        # silently active. That is the outcome the waiver report exists to prevent, so an
        # unattributed waiver is named rather than omitted.
        for row in result.get("waivers_unattributed") or []:
            print(f"  WAIVED {row['stage']}: in force by {row['decision']}, scoped to "
                  f"{row['scope'] or 'every unit'} - NOT carried by any unit this lane judges "
                  f"(it judges stories), so it is reported here rather than left silent")
        tally: dict[str, int] = {}
        for u in result["units"]:
            if not u["conformant"]:
                # An untouched unit is still NAMED, marked as what it is: reported, not judged.
                mark = "ADVISORY (outside this diff) " if u.get("scoped_out") else ""
                print(f"  {mark}{u['id']} ({u['status']}): missing {missing_detail(u)}")
                if u.get("scoped_out"):
                    continue  # advisory faults do not steer this run's guidance
                for m in u["missing"]:
                    tally[m] = tally.get(m, 0) + 1
        hints = sdlc_md.remediation_lines("conformance", tally)
        if hints:
            print("Guidance:")
            for h in hints:
                print(f"  - {h}")
            bulk = _bulk_missed(result)
            if bulk:
                print(f"  note: most units miss {', '.join(bulk)} - likely an unadopted "
                      "discipline or template shape, not per-unit drift; adopt it or scope conformance.")
            # The two whole-batch levers, named so the operator need not already know them.
            # The backfill lever clears the VERIFIED stage and nothing else, so it is offered
            # only when a unit actually misses that stage. Printed under a missing-critiqued
            # failure it aimed the operator at a gate that was already green.
            print(f"  remedy: {REMEDY_CUTOFF}")
            if "verified" in tally:
                print(f"  remedy: {REMEDY_BACKFILL}")
    # A repo-wide failure is still a failure: attributing it once must not make it exit clean.
    return 1 if (result["summary"]["nonconformant"]
                 or result["summary"].get("global_failures")) else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="SDLC Studio lifecycle-conformance check.")
    sub = parser.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="Check each story passed the required lifecycle stages.")
    c.add_argument("--root", default=".", help="Repo root (default: .)")
    c.add_argument("--changed", action="store_true",
                   help="Judge only the stories this working tree touched (staged, unstaged or "
                        "untracked). Untouched units are still reported, as advisory; the "
                        "repo-wide stages still run and still fail. With no git answer the "
                        "whole workspace is judged")
    c.add_argument("--format", choices=("text", "json"), default="text")
    c.set_defaults(func=cmd_check)
    sdlc_md.add_global_root(parser)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    # Resolve the root ONCE and write it back, so every verb below anchors on the same
    # tree. Resolving it at only one call site let the two disagree - the resolved value
    # guarded the run while each verb still wrote through a bare `--root .`, so a run
    # from a subdirectory acted on a stray workspace beside the cwd and exited 0.
    args.root = str(sdlc_md.resolve_root(args))
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(outside_text.run(main, catch=False))
