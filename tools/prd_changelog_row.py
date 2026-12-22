#!/usr/bin/env python3
"""A commit that changes `sdlc-studio/prd.md` owes the PRD's Changelog a row naming its unit.

The commit-msg hook calls `check` with the message file git handed it, so the rule is judged on
this machine, over the message being committed and the PRD staged in the index, before any suite
is run or sent to a gate host (which would see neither: it judges a commit wrapped around the
staged tree under a message of its own). `tools/tests/test_lean_prd_refresh.py` imports
`section`, `UNIT_ID_RE` and `revision_problems` from here to judge committed history by the same
rule, so there is one definition of it.

Exit codes of `check`: 0 when the PRD is not changed in the index or the Changelog has the row,
1 with the reason when it has not. A message or index that cannot be read exits 0: this check
never blocks a commit it cannot judge.

Only the subject names the unit: a unit id in the message body alone does not count. The index is
judged against HEAD, and a commit-msg hook has no reliable signal that the commit is an amend
(git passes it only the message file), so `git commit --amend` is judged as a new commit on top
of HEAD: renaming a landed PRD commit to a unit with no row is let through, and an amend that
drops the PRD change from the commit is refused although nothing is left to judge. The
committed-history check in test_lean_prd_refresh.py, run at push, judges the final commit.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

PRD = "sdlc-studio/prd.md"
#: A unit id as the Changelog rule reads it from a subject.
UNIT_ID_RE = re.compile(r"\b(?:US|BG|CR|RFC|EP|D)\d{4}\b")


def section(text: str, heading: str) -> str:
    """The body under `heading` (a whole heading line), up to the next heading of its level or
    above; empty when the heading is absent."""
    level = len(heading) - len(heading.lstrip("#"))
    m = re.search(rf"^{re.escape(heading)}\s*$(.*?)(?=^#{{1,{level}}}\s|\Z)", text, re.M | re.S)
    return m.group(1) if m else ""


def revision_problems(prd: str, commits: list[tuple[str, str]]) -> list[str]:
    """Each commit whose subject names no unit that the PRD's Changelog table names, and whose
    hash it does not name either; empty when every content change has its row."""
    table = section(prd, "## Changelog")
    problems = []
    for sha, subject in commits:
        units = UNIT_ID_RE.findall(subject)
        if not any(re.search(rf"\b{u}\b", table) for u in units) and sha[:8] not in table:
            problems.append(f"{sha[:8]} ({subject[:60]}) changed the PRD and the Changelog table "
                            f"names none of {units or 'its hash'}: the row must name the "
                            f"committing unit's own id")
    return problems


def _git(root: Path, *args: str, stdin: str | None = None) -> subprocess.CompletedProcess:
    # UTF-8 with replacement, never the locale's codec: under an 8-bit locale the replacement
    # character cannot be encoded, and a staged PRD with one stray byte cannot be decoded; either
    # would refuse a commit with a traceback instead of judging it.
    return subprocess.run(["git", *args], cwd=root, input=stdin, capture_output=True,
                          encoding="utf-8", errors="replace", check=False)


def message_subject(root: Path, message: str) -> str | None:
    """The first line of `message` once git's own comment handling has run over it (`git
    stripspace --strip-comments`, so `core.commentChar` is honoured), or None when nothing is
    left or git cannot say. Read from the text handed in, never from a file git left behind."""
    run = _git(root, "stripspace", "--strip-comments", stdin=message)
    if run.returncode:
        return None
    lines = run.stdout.splitlines()
    return lines[0] if lines else None


def staged_problems(prd: str, subject: str | None) -> list[str]:
    """Why a commit with this subject, carrying the staged `prd`, owes a Changelog row it lacks:
    one reason, empty when a unit the subject names already has its row."""
    units = UNIT_ID_RE.findall(subject or "")
    if not units:
        return [f"{PRD} is changed and the commit subject names no unit: name the unit in the "
                f"subject (for example `fix(BG1234): ...`), then give the Changelog table a row "
                f"naming that id"]
    table = section(prd, "## Changelog")
    if any(re.search(rf"\b{u}\b", table) for u in units):
        return []
    return [f"{PRD} is changed and the Changelog table names none of {', '.join(units)}: add a "
            f"row naming {units[0]}, the committing unit's own id"]


def check(root: Path, message_file: Path) -> list[str]:
    """The reasons the staged PRD change owes a row it lacks; empty when the PRD is not staged
    as changed, the row is there, or the message or index cannot be read."""
    if _git(root, "diff", "--cached", "--quiet", "--", PRD).returncode != 1:
        return []
    staged = _git(root, "show", f":{PRD}")
    try:
        # Replace what is not UTF-8: a message in another encoding (i18n.commitEncoding) still
        # carries its ASCII unit id, and a decode error must never refuse a commit.
        message = message_file.read_bytes().decode("utf-8", errors="replace")
    except OSError:
        return []
    if staged.returncode:
        return []
    subject = message_subject(root, message)
    return staged_problems(staged.stdout, subject)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Refuse a staged sdlc-studio/prd.md change whose Changelog has no row "
                    "naming the unit in the commit message's subject.")
    sub = parser.add_subparsers(dest="command", required=True)
    one = sub.add_parser("check", help="judge the staged PRD against a commit message file")
    one.add_argument("message_file", type=Path, help="the file git passes the commit-msg hook")
    one.add_argument("--root", type=Path, default=Path("."), help="the repository (default .)")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    problems = check(args.root.resolve(), args.message_file)
    for problem in problems:
        print(f"prd-changelog-row: {problem}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
