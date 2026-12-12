"""A corrected spend for a sealed run, kept in a tracked ledger beside the reports.

A run whose meter read wrong is closed and signed with that reading, and its signature covers
the page as filed. The correction therefore never touches the page, its JSON, the run archive
or the tracked record that carries the signature: it is appended to `LEDGER_REL`, one JSON
object per line in a fixed key order, so a diff of the ledger shows exactly the row added.

A run's corrections are read in ledger order: the last row for a run is its current correction
and every earlier row for it is superseded. No row is ever rewritten or removed.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

from lib import run_state, sdlc_md

#: The tracked ledger, beside the report pages and the tracked run records.
LEDGER_REL = run_state.TRACKED_REL.parent / "spend-corrections.jsonl"

#: The key order every row is written in, so each row reads the same way in a diff.
ROW_KEYS = ("run", "usd", "priced", "basis", "reason", "author", "at")

#: A whole run id and nothing else, so `--run` can never name a path outside the records.
_RUN_ID = re.compile(r"RUN-[0-9A-Za-z]+")


class CorrectionError(ValueError):
    """Refused input, worded to name what to fix. Nothing is written when it is raised."""


def ledger_path(root: Path | str) -> Path:
    return Path(root) / LEDGER_REL


def parse_usd(raw: str) -> float:
    """`raw` as a finite, non-negative dollar figure, else `CorrectionError` naming `--usd`."""
    try:
        value = float(str(raw).strip())
    except ValueError:
        raise CorrectionError(f"--usd {raw!r} is not a number - give the dollars as a "
                              f"figure such as 12.34") from None
    if not math.isfinite(value) or value < 0:
        raise CorrectionError(f"--usd {raw!r} must be a finite figure of 0 or more")
    return value


def parse_priced(raw: str) -> int:
    """`raw` as a whole, non-negative count of priced tokens, else `CorrectionError` naming
    `--priced`."""
    text = str(raw).strip()
    if not re.fullmatch(r"[0-9]+", text):
        raise CorrectionError(f"--priced {raw!r} must be a whole count of priced tokens, "
                              f"0 or more, such as 5000000")
    return int(text)


def _text(flag: str, raw: str | None) -> str:
    text = (raw or "").strip()
    if not text:
        raise CorrectionError(f"{flag} is empty - say it in words")
    return text


def sealed_run(root: Path | str, run_id: str) -> dict:
    """The tracked record of `run_id` when it is closed and signed, else `CorrectionError`
    naming why: a malformed id, no tracked record, an unreadable one, or a run not sealed."""
    if not _RUN_ID.fullmatch(str(run_id or "")):
        raise CorrectionError(f"--run {run_id!r} is not a run id - give one such as "
                              f"RUN-01M9G9F2")
    try:
        rec = run_state.read_tracked(root, run_id)
    except run_state.RunStateError as exc:
        raise CorrectionError(str(exc)) from None
    if not rec:
        if _open_here(root, run_id):
            raise CorrectionError(f"{run_id} is open - a spend is corrected only after the "
                                  f"run is closed and `sprint.py sign` seals it")
        raise CorrectionError(f"{run_id} has no tracked run record at "
                              f"{run_state.TRACKED_REL.as_posix()}/{run_id}.json - name a "
                              f"signed run")
    if rec.get("outcome") not in run_state.CLOSED or not rec.get("signature"):
        opened = "is open and " if rec.get("outcome") == run_state.RUNNING else ""
        raise CorrectionError(f"{run_id} {opened}is not sealed (outcome {rec.get('outcome')!r}, "
                              f"{'signed' if rec.get('signature') else 'unsigned'}) - a spend "
                              f"is corrected only after `sprint.py sign`")
    return rec


def _open_here(root: Path | str, run_id: str) -> bool:
    """True when this checkout's run state holds `run_id` still running. A run state that
    cannot be read answers False, so the refusal falls back to naming the missing record."""
    try:
        state = run_state.read(root)
    except run_state.RunStateError:
        return False
    return state.get("run_id") == run_id and state.get("outcome", run_state.RUNNING) == \
        run_state.RUNNING


def read_rows(root: Path | str) -> list[dict]:
    """Every row of the ledger, in order; [] when it does not exist. RAISES `CorrectionError`
    naming the line of a row that does not parse, since a damaged ledger is not an empty one."""
    p = ledger_path(root)
    try:
        text = p.read_text(encoding="utf-8")
    except FileNotFoundError:
        return []
    rows = []
    for n, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except ValueError:
            row = None
        if not isinstance(row, dict):
            raise CorrectionError(f"{LEDGER_REL.as_posix()} line {n} is not a correction "
                                  f"row - repair it before recording another")
        rows.append(row)
    return rows


def record(root: Path | str, run_id: str, usd: str, priced: str, basis: str, reason: str,
           author: str | None) -> dict:
    """Append one correction row for the sealed run `run_id` and return it. Every input is
    judged before anything is written; a refusal raises `CorrectionError` and writes nothing.
    The ledger is read and rewritten whole through `atomic_write`, existing rows unchanged,
    under `sdlc_md.allocation_lock`, so a concurrent recorder waits rather than losing a row;
    a lock that cannot be taken is refused as `CorrectionError` with nothing written."""
    row = {"run": None, "usd": parse_usd(usd), "priced": parse_priced(priced),
           "basis": _text("--basis", basis), "reason": _text("--reason", reason),
           "author": _text("--author", author), "at": sdlc_md.now_iso8601()}
    sealed_run(root, run_id)
    row["run"] = run_id
    line = json.dumps({k: row[k] for k in ROW_KEYS}, ensure_ascii=False)
    p = ledger_path(root)
    try:
        with sdlc_md.allocation_lock(root):
            rows = read_rows(root)
            old = p.read_text(encoding="utf-8") if rows else ""
            if old and not old.endswith("\n"):
                old += "\n"
            sdlc_md.atomic_write(p, old + line + "\n")
    except (sdlc_md.AllocationLockTimeout, sdlc_md.AllocationLockError) as exc:
        raise CorrectionError(str(exc)) from None
    return row


def original_spend(root: Path | str, rec: dict) -> dict:
    """The spend the run's filed report page states, read only: its Estimates `Dollar cost`
    and `Priced cost` actuals as filed, each None when the page or the row is absent."""
    report_id = rec.get("report") or ""
    out = {"report": report_id or None, "usd": None, "priced": None}
    try:
        page = json.loads((Path(root) / run_state.TRACKED_REL.parent / f"{report_id}.json")
                          .read_text(encoding="utf-8")) if report_id else {}
    except (OSError, ValueError):
        page = {}
    for sec in (page.get("sections") or []) if isinstance(page, dict) else []:
        if not isinstance(sec, dict) or sec.get("key") != "estimates":
            continue
        for row in sec.get("rows") or []:
            measure = (row.get("est_measure") or {}).get("value")
            actual = (row.get("est_actual") or {}).get("value")
            if measure == "Dollar cost":
                out["usd"] = actual
            elif measure == "Priced cost":
                out["priced"] = actual
    return out


def show(root: Path | str, run_id: str) -> dict:
    """The sealed run's original spend, its current correction (None when it has none) and
    the corrections it superseded, oldest first."""
    rec = sealed_run(root, run_id)
    mine = [r for r in read_rows(root) if r.get("run") == run_id]
    return {"run": run_id, "original": original_spend(root, rec),
            "current": mine[-1] if mine else None, "superseded": mine[:-1]}


def _usd(v) -> str:
    return f"${v:,.2f}" if isinstance(v, (int, float)) else str(v if v is not None else
                                                               "not stated")


def _priced(v) -> str:
    return f"{v:,}" if isinstance(v, int) else str(v if v is not None else "not stated")


def _row_text(r: dict) -> str:
    return (f"{_usd(r.get('usd'))}, {_priced(r.get('priced'))} priced tokens, recorded "
            f"{r.get('at')} by {r.get('author')}\n    basis: {r.get('basis')}\n"
            f"    reason: {r.get('reason')}")


def render(view: dict) -> str:
    """`show`'s view as text: the original reading, then current, then superseded."""
    o = view["original"]
    lines = [f"{view['run']} spend",
             f"  original (as signed on {o['report'] or 'no report'}): {_usd(o['usd'])}, "
             f"{_priced(o['priced'])} priced tokens"]
    cur = view["current"]
    lines.append(f"  current: {_row_text(cur)}" if cur else
                 "  current: no correction recorded - the original stands")
    for r in reversed(view["superseded"]):
        lines.append(f"  superseded: {_row_text(r)}")
    return "\n".join(lines)
