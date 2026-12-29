#!/usr/bin/env python3
"""SDLC Studio acceptance-criteria verifier.

Parses story files for AC sections, runs each AC's Verify expression
against the live codebase, and updates the Verified state in place.
Writes a report to sdlc-studio/.local/verify-report.json.

Verifier DSL (one expression per AC):

    pytest <node>            Run pytest, pass on exit 0
    jest <pattern>           Run jest -t <pattern>
    vitest <pattern>         Run vitest run -t <pattern>
    go <path> -run <node>    Run go test -run <node> <path>
    file <path>              File must exist
    grep <regex> <path_glob> Ripgrep must find at least one match
    http <METHOD> <URL> -- <jq_expr>
                             curl + jq assertion
    shell <cmd>              Arbitrary shell, pass on exit 0

An unrecognised expression is an invalid verifier (exit 2), not a silent shell run;
prefix `shell` to run one, or pass --allow-shell-fallback for the legacy behaviour.
Shell-backed verbs are gated by story provenance and --no-shell (the trust boundary).

Trust boundary (verifiers run against possibly-untrusted content):
  - Shell-backed verbs (shell/eval/http/fallback) run only when `allow_shell` is set;
    a story stamped `Provenance: external`, or delivering a request so stamped or on no file, does
    not run them unless `--allow-external` is passed.
  - The `http` verb has a scheme floor enforced in every mode - only http/https, so a
    `file://`/`ftp://`/`gopher://` SSRF target is refused. Setting SDLC_VERIFY_HTTP_HOSTS
    (comma-separated) turns on restricted mode: a target host outside the allow-list is
    refused (and a relative URL, having no host, is refused).
  - The complementary mutation gate's `--test` command runs under the SAME boundary: it is
    an operator-authored shell command, trusted exactly as a `shell` Verify line is (see
    scripts/mutation.py).
"""
from __future__ import annotations

import argparse
import ast
import collections
import contextlib
import doctest
import glob
import tempfile
import hashlib
import json
import os
import re
import shlex
import shutil
import signal
import stat
import subprocess
import sys
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import outside_text, run_state, sdlc_md  # noqa: E402

# -----------------------------------------------------------------------------
# AC parsing (regexes live in the shared lib; aliased here for local use)
# -----------------------------------------------------------------------------

AC_HEADING_RE = sdlc_md.AC_HEADING_RE
AC_BULLET_RE = sdlc_md.AC_BULLET_RE
VERIFY_RE = sdlc_md.VERIFY_RE
VERIFIED_RE = sdlc_md.VERIFIED_RE
#: Any `Verified:` bullet at all, whatever it claims - used only to tell an UNREADABLE
#: verdict apart from an absent one, which the vocabulary pattern cannot do.
_VERIFIED_ANY_RE = re.compile(r"^\s*-?\s*\*\*Verified:\*\*\s*\S", re.IGNORECASE)
#: The state recorded for a `Verified:` line whose value is outside the vocabulary.
_UNREADABLE = "unreadable"
#: The note this tool appends to a verdict IT wrote. The author and the tool used to write the
#: identical line - `no (<date>)` - so provenance could not be read from the file at all, and any
#: rule keyed on the line's shape either destroyed the author's disclosure or froze the tool's own
#: downgrade forever. Marking our own writes is the only thing that makes the two distinguishable.
#: A non-positive verdict NOT carrying this note is therefore read as the author's and is protected,
#: which is the safe default: the cost of being wrong is one manual edit, against silently
#: destroying a disclosure.
_DOWNGRADE_NOTE = "downgraded by verify_ac - the selector was red at verification time"


@dataclass
class ACBlock:
    """An acceptance-criterion block parsed out of a story file."""

    heading_line: int  # 0-indexed
    ac_id: str
    title: str
    verify_line: int | None = None
    verifier: str | None = None
    verified_line: int | None = None
    verified_state: str | None = None
    verified_reason: str = ""
    verified_when: str | None = None
    # The line index where a new Verified line should be inserted if absent.
    # Defaults to just after the Verify line, or just after the last bullet
    # of the AC block.
    insert_after: int | None = None
    #: Verify expressions after the first in this block. The runner executes every one of
    #: them (`verifiers`) and passes the criterion only when all pass; once only the
    #: first ran, so a second line that failed was a false green. The stamp, conformance and
    #: selector tools still read `verifier` alone, which is why `lint` refuses the shape.
    extra_verifiers: list[str] = field(default_factory=list)
    #: The `## ` heading this block sits under, or "" above the first one. A criterion written
    #: under `## Impact` or `## Revision History` parses like any other, and the runner used to
    #: execute it while the seat brief, which reads the section alone, never showed it.
    section: str = ""

    @property
    def verifiers(self) -> list[str]:
        """Every Verify expression in the block, in order; empty when it carries none."""
        return [self.verifier, *self.extra_verifiers] if self.verifier is not None else []


def ac_fingerprint(text: str) -> str:
    """Hash what a verification result actually depends on: the ACs and their verifiers.

    File mtime is the wrong staleness signal for a green verify entry - a Status
    transition, a Revision History row, or this script's own `**Verified:**` stamp all
    bump mtime without changing a single thing the run judged, so a correct green was
    reported as "edited after it was last verified". The fingerprint covers each AC's id,
    title and Verify command and nothing else, so a metadata-only edit leaves it identical
    while any change to an AC or its verifier (added, removed, retitled, re-pointed)
    changes it. Prose inside an AC body is deliberately excluded: it cannot change what
    the verifier executes.
    """
    import hashlib
    parts = [   # one verifier joins to itself, so a single-line block hashes as it always has
        f"{b.ac_id}\x1f{b.title.strip()}\x1f{chr(0x1d).join(v.strip() for v in b.verifiers)}"
        for b in criteria_blocks(text)     # what the run judged, never a block it skipped
    ]
    return hashlib.sha256("\x1e".join(parts).encode("utf-8")).hexdigest()


def parse_story(text: str) -> list[ACBlock]:
    """Extract AC blocks from story markdown."""
    lines = text.splitlines()
    # what follows a break that only Unicode calls one (U+2028, a form feed) reads as part of the
    # line before it, so it opens no criterion and is no Verify line that nobody saw
    within = [False, *(not ln.endswith(("\n", "\r")) for ln in text.splitlines(keepends=True))]
    blocks: list[ACBlock] = []
    current: ACBlock | None = None

    def flush() -> None:
        """Append the in-progress AC block, if any, to the result list."""
        if current is not None:
            blocks.append(current)

    fence = None          # (char, length) of the OPEN fence, or None
    section = ""
    for i, line in enumerate(lines):
        if within[i]:
            continue
        stripped = line.lstrip()
        # A fenced code block inside an AC is an ILLUSTRATION, not a directive: a
        # `- **Verify:**` line shown as an example inside ``` must never be picked up and
        # executed. Skip fenced contents (the fence does not end the current AC block).
        # One shared CommonMark tracker (sdlc_md.fence_step), never a local rule: two parsers
        # with their own copy disagreed about where a block ended, and the disagreement put an
        # illustrative Verify line outside the fence, where it became a LIVE shell verifier.
        fence, is_fence_line = sdlc_md.fence_step(stripped, fence)
        if is_fence_line or fence is not None:
            continue
        if line.startswith("## "):
            section = line[3:].strip()
            # A criterion ends with its section. Left open, it took every later `Verify:` line
            # (a `## Closed <date>` record, an update note) as its own and executed it.
            flush()
            current = None

        m = AC_HEADING_RE.match(line)
        if m:
            flush()
            current = ACBlock(
                heading_line=i,
                ac_id=m.group(1),
                title=(m.group(2) or "").strip(),
                section=section,
            )
            continue

        # Bullet-style AC: `- **AC1:** ...` (the compact form the shared parser
        # also recognises). Without this, bullet-AC stories parse to zero ACs
        # and the verifier passes vacuously.
        bm = AC_BULLET_RE.match(line)
        if bm:
            flush()
            current = ACBlock(
                heading_line=i,
                ac_id=bm.group(1),
                title=(bm.group(2) or "").strip(),
                section=section,
            )
            continue

        if current is None:
            continue

        vm = VERIFY_RE.match(line)
        if vm:
            if current.verify_line is None:
                current.verify_line = i
                current.verifier = vm.group(2).strip()
                current.insert_after = i
            else:
                # Silently dropped before BG0265. Recorded now so a caller can say so.
                current.extra_verifiers.append(vm.group(2).strip())
            continue

        rm = VERIFIED_RE.match(line)
        if rm and current.verified_line is None:
            current.verified_line = i
            current.verified_state = rm.group(2).lower()
            current.verified_when = (rm.group(3) or "").strip()
            current.verified_reason = (rm.group(4) or "").lstrip("- ").strip()
            continue
        # A line that announces a verdict but whose VALUE is outside the vocabulary. Before
        # BG0733 this was indistinguishable from a criterion carrying no `Verified:` line: the
        # parser saw nothing, the writer inserted a fresh `yes` ABOVE it, and the criterion ended
        # up holding two contradictory verdicts. An unreadable claim is not an absent one.
        if _VERIFIED_ANY_RE.match(line) and current.verified_line is None:
            current.verified_line = i
            current.verified_state = _UNREADABLE
            current.verified_reason = line.split("**Verified:**", 1)[-1].strip()
            continue

        # Track the last bullet line inside the AC so we know where to
        # insert a new Verified line if we need to create one later. A
        # Verify line, once seen, is the preferred anchor (canonical order
        # is Given / When / Then / Verify / Verified) and must not be
        # displaced by later bullets.
        if line.strip().startswith("-") and current.verify_line is None:
            current.insert_after = i

    flush()
    return blocks


# Case-insensitive, and a heading that carries more words after the name (`## Acceptance
# Criteria (revised)`) is still the section, as `sdlc_md.count_acs` accepts it. The name must
# LEAD the heading here: a heading about the criteria (`## Notes on Acceptance Criteria`) is
# not the section, where count_acs would take it as one - no corpus heading holds that shape
_SECTION_RE = re.compile(r"(?mi)^##\s+acceptance criteria\b")


def has_criteria_section(text: str) -> bool:
    """Whether the artefact carries a `## Acceptance Criteria` heading at all."""
    return _SECTION_RE.search(text) is not None


def criteria_section(text: str) -> str:
    """The text under each `## Acceptance Criteria` heading, and any such heading that says more
    than those words or follows the first, walked as `parse_story` walks the page: a line quoted
    in a code fence opens and ends nothing. Empty when no heading stands outside a fence. A break
    that only Unicode calls one may put a heading in the middle of a line: it can open a section,
    so that nothing is left out, and never ends one."""
    out: list[str] = []
    fence, inside, whole = None, False, True
    for line in text.splitlines(keepends=True):
        starts, whole = whole, line.endswith(("\n", "\r"))
        is_fence_line = False
        if starts:
            fence, is_fence_line = sdlc_md.fence_step(line.lstrip(), fence)
        if not is_fence_line and fence is None:
            opens = _SECTION_RE.match(line) is not None
            if opens or (starts and line.startswith("## ")):
                inside = opens
                if not out and line.split()[1:] == ["Acceptance", "Criteria"]:
                    continue
        if inside:
            out.append(line)
    # the indentation of the first line is kept: it says what the line belongs to
    return "".join(out).strip("\r\n") if "".join(out).strip() else ""


def _in_section(block: ACBlock) -> bool:
    return block.section.strip().lower().startswith("acceptance criteria")


def criteria_blocks(text: str) -> list[ACBlock]:
    """The criteria a reader may act on: the blocks INSIDE `## Acceptance Criteria` when the
    section exists, and every block in the file when it does not.

    One answer for the runner, the lint, the plan deriver and the seat brief. The runner used
    to execute every `**ACn**` block wherever it sat while the brief read the section alone,
    so a criterion under `## Impact` was verified and never judged. An artefact with NO section
    keeps the whole-file read in both readers - narrowing the runner there turned fifteen tests
    red - and `validate check` refuses that shape instead."""
    blocks = parse_story(text)
    if not has_criteria_section(text):
        return blocks
    return [b for b in blocks if _in_section(b)]


def stray_verify_lines(text: str) -> list[tuple[int, str, str]]:
    """`(line number, heading, expression)` for each `Verify:` line OUTSIDE `## Acceptance
    Criteria` that no criterion holds: a history or update note's line, which no run executes.
    A fenced line is an illustration, and a line under a misplaced criterion is named with that
    criterion, so neither is listed. Empty when the section is absent, as `misplaced_criteria`."""
    if not has_criteria_section(text):
        return []
    out: list[tuple[int, str, str]] = []
    fence, section, in_block = None, "", False   # walked as `parse_story` walks it
    for i, line in enumerate(text.splitlines()):
        fence, is_fence_line = sdlc_md.fence_step(line.lstrip(), fence)
        if is_fence_line or fence is not None:
            continue
        if line.startswith("## "):
            section, in_block = line[3:].strip(), False
        if AC_HEADING_RE.match(line) or AC_BULLET_RE.match(line):
            in_block = True
            continue
        m = VERIFY_RE.match(line)
        if m and not in_block and not section.lower().startswith("acceptance criteria"):
            out.append((i + 1, section, m.group(2).strip()))
    return out


def misplaced_criteria(text: str) -> list[tuple[str, str]]:
    """`(ac_id, heading)` for each criterion sitting OUTSIDE `## Acceptance Criteria` in an
    artefact that has the section. Empty when the section is absent: that shape is refused as
    a whole by `validate check`, not block by block."""
    if not has_criteria_section(text):
        return []
    return [(b.ac_id, b.section) for b in parse_story(text) if not _in_section(b)]


# -----------------------------------------------------------------------------
# Verifier execution
# -----------------------------------------------------------------------------


@dataclass
class VerifierResult:
    ok: bool
    kind: str
    exit_code: int
    stdout: str
    stderr: str
    duration_ms: int
    score: float | None = None  # graded `eval` verifier score, if any
    vacuous: bool = False  # exited clean having run no tests at all
    partly_skipped: bool = False  # a clean pytest run that skipped some of what it selected


# A filtered runner that matches nothing can exit 0: `unittest` only began returning 5 for
# "no tests ran" in Python 3.12 (the skill supports 3.10+), and `go test -run NoMatch` exits 0
# on every version. An AC whose test class is renamed or deleted then turns into a green no-op -
# exit 0 proving nothing ran rather than that anything held.
#
# Vacuity is decided PER RUNNER FAMILY, from that family's own output and nothing else. A
# blob-wide "did anything pass?" veto was tried and removed: `shell` verifiers routinely run
# `make test` / `npm run check`, and any co-running linter or coverage tool printing "12 passed"
# then silenced the whole gate. Disarming this check is a worse failure than the false alarm it
# was added to fix, so nothing outside a family's own summary may speak for it.
#
# A run can also be empty WITHOUT being zero-count: every selected test skipped. That exits 0
# and prints a summary with real counts in it, so it is judged by reading those counts rather
# than by matching an empty-run phrase - see `_all_skipped` and the per-family signatures below.
#
# For the zero-count case, only `go` and `jest` need a counter-signature, because only they
# report PER UNIT and can say "nothing here" beside a real result. `unittest` and `pytest` each
# print exactly one summary, and their empty and non-empty forms are mutually exclusive ("Ran 0
# tests" vs "Ran 9 tests"; "no tests ran" vs "3 passed, 90 deselected"), so they are judged on
# their own line with no veto.

# unittest: one summary line, exclusive.
_UNITTEST_ZERO = re.compile(r"^Ran 0 tests? in ", re.M)
# pytest: one summary line, exclusive. `--collect-only` reports "collected".
_PYTEST_ZERO = re.compile(r"^(?:=+ )?no tests (?:ran|collected)\b", re.M | re.I)
# pytest again: an ALL-SKIPPED run is not "no tests ran". Collection worked, the node exists,
# the process exits 0 and prints "1 skipped in 0.01s" - and nothing executed. The batch path
# has always refused a skip (`_parse_junit_xml`: a <skipped> case is not a pass), so without
# this the two paths returned opposite verdicts for one run. Matched only when the summary
# counts nothing that ran: "1 passed, 1 skipped" does not match, because a test did run.
# Counts pytest prints after `skipped` and that still mean nothing ran are allowed through.
_PYTEST_ONLY_SKIPPED = re.compile(
    r"^(?:=+ )?\d+ skipped(?:, \d+ (?:deselected|warnings?))* in \d", re.M | re.I)
# The same hole is open in every other family, and each needs its OWN signature because each
# reports skips differently. `unittest` is the one that matters most: it is this repository's
# own default runner, so the silent pass was live on the path the project itself uses.
#
# unittest prints BOTH a run count and a skip count, so the two are compared rather than
# pattern-matched: "Ran 4 tests" beside "OK (skipped=1)" means three tests really ran. Counts
# are summed across the blob so a `shell` line that runs two suites is judged on the whole:
# one empty run beside a real one is not vacuous, both empty is.
_UNITTEST_RAN = re.compile(r"^Ran (\d+) tests? in ", re.M)
_UNITTEST_OK_SKIPPED = re.compile(r"^OK \([^)]*\bskipped=(\d+)", re.M)
# jest: "Tests:  1 skipped, 2 passed, 3 total". A `todo` test never runs either, so it counts
# with the skips - calling it "ran" would stamp a run of nothing but todos green.
_JEST_TESTS_LINE = re.compile(r"^Tests:[ \t]+(.+)$", re.M)
# vitest: "Tests  2 passed | 1 skipped (3)", the total in brackets. The `Test Files` line above
# it does not match: `Tests` must be followed by whitespace, and there it is followed by " Files".
_VITEST_TESTS_LINE = re.compile(r"^[ \t]*Tests[ \t]+(.+?)[ \t]*\((\d+)\)[ \t]*$", re.M)
# go: `go test` WITHOUT -v prints `ok pkg 0.002s` whether every test passed or every test
# called t.Skip, so a non-verbose all-skipped run is genuinely indistinguishable from a green
# one and is not detectable here. With -v each test prints its own outcome line, and that is
# judged: every outcome a SKIP means nothing ran. A parent test whose subtests all skip is
# itself reported PASS, so such a run reads as not-vacuous - a miss, never a false alarm.
_GO_OUTCOME = re.compile(r"^[ \t]*--- (PASS|FAIL|SKIP|BENCH)\b", re.M)
_COUNT_WORD = "(?:^|[ \t|,])(\\d+) {}\\b"
# go: one line per PACKAGE. `?  pkg [no test files]` and `ok pkg 0.0s [no tests to run]` are
# normal output of a green `./...` run, so the whole run is empty only when EVERY package line
# says so.
_GO_PKG_LINE = re.compile(r"^(?:ok|\?|FAIL)\s+\S+.*$", re.M)
_GO_PKG_EMPTY = re.compile(r"\[no tests? (?:to run|files)\]")
# The testing package's own warning, printed inside the test binary when -run matched nothing.
# It is the fallback when no package summary line is present to judge.
_GO_WARN = re.compile(r"^testing: warning: no tests to run$", re.M)
# jest/vitest: one project may report none beside another that passed.
_JEST_ZERO = re.compile(r"^No tests? (?:found|files found)", re.M)
_JEST_RAN = re.compile(r"^PASS\b", re.M)

# Only the verbs that RUN a test suite are judged for vacuity. `file`/`grep`/`http` have no
# concept of a test count, and `grep` in particular could match a signature inside the very
# file it is searching.
_TEST_KINDS = {"pytest", "jest", "vitest", "go", "shell", "fallback"}


def _go_ran_nothing(blob: str) -> bool:
    """True when go reported package results and every one of them ran no tests."""
    pkgs = _GO_PKG_LINE.findall(blob)
    if pkgs:
        return all(_GO_PKG_EMPTY.search(line) for line in pkgs)
    # No package summary to weigh: the testing package's warning is on its own unambiguous
    # evidence that the filter matched nothing.
    return bool(_GO_WARN.search(blob))


def _jest_ran_nothing(blob: str) -> bool:
    """True when jest/vitest found no tests and no project reported a pass."""
    return bool(_JEST_ZERO.search(blob)) and not _JEST_RAN.search(blob)


def _ran_no_tests(kind: str, stdout: str, stderr: str) -> bool:
    """True when a clean exit came from a runner that executed nothing at all."""
    if kind not in _TEST_KINDS:
        return False
    blob = f"{stdout}\n{stderr}"
    pytest_zero = (_PYTEST_ZERO.match(_pytest_closing_line(stdout, stderr)) if kind == "pytest"
                   else _PYTEST_ZERO.search(blob))
    return bool(_UNITTEST_ZERO.search(blob)
                or pytest_zero
                or _go_ran_nothing(blob)
                or _jest_ran_nothing(blob)
                or _all_skipped(kind, stdout, stderr))


def _pytest_all_skipped(blob: str) -> bool:
    """True when pytest's summary reports skips and nothing that actually ran."""
    return bool(_PYTEST_ONLY_SKIPPED.search(blob))


# A run that skips SOME of its selected tests is not vacuous, since one ran, but the criterion
# ran only in part, and the skipped test is often the one carrying its behaviour (a render test
# behind an `importorskip` the gate's interpreter lacks). Judged for the `pytest` verb alone,
# whose command asks pytest for its skip report (`-rfEs`); a `shell` line keeps its own verdict.
# The summary line's count decides; the report's lines only name what it counted.
_PYTEST_SUMMARY = re.compile(r"^(?:=+ )?(\d+ \w+(?:, \d+ \w+)*) in \d", re.M)
# A skip mark on a class or a module is folded with no line: `SKIPPED [2] tests/test_e.py: off`.
_PYTEST_SKIP_FOLDED = re.compile(r"^SKIPPED \[(\d+)\] (.+?)(?::(\d+))?: (.*)$", re.M)
_PYTEST_SKIP_NODE = re.compile(r"^SKIPPED (\S+::\S+) - (?:Skipped: )?(.*)$", re.M)
_TEST_DEFS = (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)


def _enclosing_test(cwd: Path, path: str, line: int) -> str:
    """`path::Class::test` for the test whose source, decorators included, holds `path:line`;
    `path:line` when the file will not parse or no test holds the line (a module-level skip).
    pytest's skip report folds by location, so this is how a report line names its test."""
    try:
        body = ast.parse(sdlc_md.read_text_safe(cwd / path)).body
    except (OSError, SyntaxError, ValueError):
        return f"{path}:{line}"
    names: list[str] = []
    while hit := next((n for n in body if isinstance(n, _TEST_DEFS)
                       and min([n.lineno] + [d.lineno for d in n.decorator_list])
                       <= line <= (n.end_lineno or n.lineno)), None):
        names.append(hit.name)
        if not isinstance(hit, ast.ClassDef):
            break
        body = hit.body
    return "::".join([path, *names]) if names else f"{path}:{line}"


def _skip_marked_class(cwd: Path, path: str, reason: str) -> str:
    """`path::Class` for each top-level class whose `skip` mark gives `reason`; `path` when none
    does, as for a module's `pytestmark`. A line-less fold carries only the file and the reason,
    so the reason is what ties it to a class."""
    try:
        body = ast.parse(sdlc_md.read_text_safe(cwd / path)).body
    except (OSError, SyntaxError, ValueError):
        return path

    def gives(dec: ast.expr) -> bool:
        if not (isinstance(dec, ast.Call)
                and getattr(dec.func, "attr", getattr(dec.func, "id", "")) == "skip"):
            return False
        given = [*dec.args[:1], *(k.value for k in dec.keywords if k.arg == "reason")]
        return any(isinstance(a, ast.Constant) and a.value == reason for a in given)

    hits = [f"{path}::{n.name}" for n in body
            if isinstance(n, ast.ClassDef) and any(gives(d) for d in n.decorator_list)]
    return ", ".join(hits) or path


def _pytest_final_summary(stdout: str, stderr: str) -> str:
    """pytest's own closing summary segment: the last on stdout, where pytest writes it, else the
    last on stderr. A summary-shaped line a test printed under `-s` comes before it, so it is
    never the one read."""
    for stream in (stdout, stderr):
        if found := _PYTEST_SUMMARY.findall(stream):
            return found[-1]
    return ""


def _pytest_closing_line(stdout: str, stderr: str) -> str:
    """pytest's own closing summary line for a `pytest` Verify line: the last line on stdout
    shaped like a count summary or a `no tests ran` line, else the last such line on stderr.
    The all-skipped and no-tests verdicts read this line alone, as the partial-skip read does,
    so a summary-shaped line a test printed under `-s` before it is never the one judged."""
    for stream in (stdout, stderr):
        lines = [ln for ln in stream.splitlines()
                 if _PYTEST_SUMMARY.match(ln) or _PYTEST_ZERO.match(ln)]
        if lines:
            return lines[-1]
    return ""


def _pytest_partial_skips(stdout: str, stderr: str, cwd: Path) -> str:
    """The partial-skip verdict for a clean pytest run naming each skipped test as `name
    (reason)`; empty when it skipped none. A skip the report does not list (a `-r` on the
    Verify line replacing ours) still counts."""
    blob = f"{stdout}\n{stderr}"
    count = _summary_count(_pytest_final_summary(stdout, stderr), "skipped")
    if not count:
        return ""
    named = [f"{node} ({reason})" for node, reason in _PYTEST_SKIP_NODE.findall(blob)]
    for n, path, line, reason in _PYTEST_SKIP_FOLDED.findall(blob):
        name = (_enclosing_test(cwd, path, int(line)) if line
                else _skip_marked_class(cwd, path, reason))
        named.append(f"{name} ({reason})" if n == "1" else f"{name} x{n} ({reason})")
    names = "; ".join(named) or "the run's report named none of them (add -rs)"
    return _PARTLY_SKIPPED_MSG.format(n=count, names=names)


def _summary_count(segment: str, word: str) -> int:
    """Total of `<n> <word>` counts in one runner summary segment."""
    return sum(int(n) for n in re.findall(_COUNT_WORD.format(word), segment))


def _unittest_all_skipped(blob: str) -> bool:
    """True when every test unittest ran was skipped: `Ran N` matched by `skipped=N`."""
    ran = sum(int(n) for n in _UNITTEST_RAN.findall(blob))
    if not ran:
        return False  # "Ran 0 tests" is the zero signature, judged separately
    return sum(int(n) for n in _UNITTEST_OK_SKIPPED.findall(blob)) == ran


def _summaries_all_skipped(rows: list[tuple[str, int]]) -> bool:
    """True when every (segment, total) summary counts a total > 0 of nothing but skips/todos."""
    if not rows:
        return False
    return all(total and _summary_count(seg, "skipped") + _summary_count(seg, "todo") == total
               for seg, total in rows)


def _jest_all_skipped(blob: str) -> bool:
    """True when jest's `Tests:` summary counts nothing but skips and todos."""
    return _summaries_all_skipped([(seg, _summary_count(seg, "total"))
                                   for seg in _JEST_TESTS_LINE.findall(blob)])


def _vitest_all_skipped(blob: str) -> bool:
    """True when vitest's `Tests` summary counts nothing but skips and todos."""
    return _summaries_all_skipped([(seg, int(total))
                                   for seg, total in _VITEST_TESTS_LINE.findall(blob)])


def _go_all_skipped(blob: str) -> bool:
    """True when go printed per-test outcomes (-v) and every one of them was a SKIP."""
    outcomes = _GO_OUTCOME.findall(blob)
    return bool(outcomes) and all(o == "SKIP" for o in outcomes)


def _all_skipped(kind: str, stdout: str, stderr: str) -> bool:
    """True when a runner selected tests, ran none of them, and exited clean anyway.

    Vacuous for a DIFFERENT reason from a filter that matched nothing, and it takes a different
    remedy - the Verify line names a test that exists, it is switched off - so the caller says
    so rather than telling the reader to re-point a selector that is fine.
    """
    if kind not in _TEST_KINDS:
        return False
    blob = f"{stdout}\n{stderr}"
    pytest_skipped = (_PYTEST_ONLY_SKIPPED.match(_pytest_closing_line(stdout, stderr))
                      if kind == "pytest" else _pytest_all_skipped(blob))
    return bool(pytest_skipped
                or _unittest_all_skipped(blob)
                or _jest_all_skipped(blob)
                or _vitest_all_skipped(blob)
                or _go_all_skipped(blob))


_VACUOUS_MSG = ("verifier exited 0 but ran NO tests - a filter that matches nothing "
                "(renamed or deleted test, stale -k/-run pattern) proves nothing. "
                "Re-point the Verify line at a test that exists.")

_SKIPPED_MSG = ("verifier exited 0 but every selected test was SKIPPED - a skipped test "
                "proves exactly as much as one that never ran. Un-skip it, or re-point the "
                "Verify line at a test that runs in this environment.")

# The names lead, so the report's 500-character cut takes the remedy before them.
_PARTLY_SKIPPED_MSG = ("verifier exited 0 but SKIPPED {n} selected test(s): {names} - the "
                       "criterion ran only in part. Un-skip them, or narrow the Verify line to "
                       "tests that run in this environment.")


# Seconds a signalled verifier group gets to end by itself before it is sent SIGKILL: time for
# a shell's trap, a test runner's interrupt teardown, or a verifier that is itself a
# `run_verifier` caller to pass the signal on to the verifiers it started in sessions of its own.
_SIGNAL_GRACE = 1.0


def _group_gone(proc: subprocess.Popen) -> bool:
    """True once `proc` is reaped and no member of its process group is left. `poll` reaps the
    leader, whose zombie would otherwise keep the group answering; it answers None while another
    thread holds the reap, which reads as not gone yet."""
    if proc.poll() is None:
        return False
    try:
        os.killpg(proc.pid, 0)
    except (ProcessLookupError, PermissionError, OSError):
        return True
    return False


def _await_groups(procs: list[subprocess.Popen], seconds: float) -> list[subprocess.Popen]:
    """Wait up to `seconds` for each of `procs`' groups to be gone; return those still there."""
    deadline = time.monotonic() + seconds
    while True:
        procs = [p for p in procs if not _group_gone(p)]
        if not procs or time.monotonic() >= deadline:
            return procs
        time.sleep(0.01)


def _signal_group(pgid: int, sig: int) -> None:
    """Send `sig` to process group `pgid`; a group already gone is not an error."""
    with contextlib.suppress(ProcessLookupError, PermissionError, OSError):
        os.killpg(pgid, sig)


def _kill_group(proc: subprocess.Popen, grace: float = 2.0) -> None:
    """End `proc`'s whole process group, so nothing it spawned outlives the verdict: SIGTERM,
    up to `_SIGNAL_GRACE` seconds to end, then SIGKILL to what is left, reap `proc`, and wait
    up to `grace` seconds until no member of the group is left.

    The SIGTERM lets a verifier that is itself a `run_verifier` caller pass the kill on to the
    verifiers it started in sessions of their own, outside this group; SIGKILL alone would kill
    it before it could. The group is `proc`'s pid (`start_new_session`). Its other members are
    reparented when `proc` dies and reaped by init, which is why the waits poll the group rather
    than `proc`. Where `os.killpg` does not exist, only `proc` is killed."""
    if not hasattr(os, "killpg"):
        with contextlib.suppress(OSError):
            proc.kill()
        proc.wait()
        return
    _signal_group(proc.pid, signal.SIGTERM)
    if _await_groups([proc], _SIGNAL_GRACE):
        _signal_group(proc.pid, signal.SIGKILL)
        proc.wait()
        _await_groups([proc], grace)


# Every verifier running now, by its process group, each led by a pid `_run_in_group` started in
# its own session. That session puts the verifier outside its caller's process group, so a
# signal sent to that group (a Ctrl-C at the terminal, `kill -TERM -- -<pgid>` from a cancel)
# no longer reaches it, and `_reap_on_signal` passes it on.
_LIVE_GROUPS: dict[int, subprocess.Popen] = {}
_PRIOR_HANDLERS: dict = {}
# Set by `_reap_on_signal` before it signals a group. While the handler waits out the grace, a
# worker thread whose verifier the signal ended would take the next queued verifier and start
# it, before the interrupt reaches the code that cancels the queue; `_refuse_if_stopping` holds
# it back. `_RELAY_SETTLED` is clear while a relay that will call the handler it replaced runs,
# since only that handler decides whether the caller carries on, and a worker waits on it before
# refusing; under the default disposition the process dies, so a worker refuses at once.
# `_RELAYS_RUNNING` counts the relays in flight, a second signal being handled inside the first.
# The stop is cleared when the last relay's replaced handler returns (its caller carries on) or
# the main thread starts a verifier (it caught the interrupt and carried on). A worker waits for
# the relays to settle until `_SETTLE_BY`, `_SETTLE_SLACK` seconds past the grace from the latest
# signal, then refuses: a handler that waits on the workers (one that drains its own pool) waits
# on a worker that waits on it, and a raise landing between a relay's count and its `try:` leaves
# the event clear, so an unbounded wait would hang the process for good.
_STOPPING = threading.Event()
_RELAY_SETTLED = threading.Event()
_RELAY_SETTLED.set()
_RELAYS_RUNNING = 0
_SETTLE_SLACK = 3.0
_SETTLE_BY = 0.0


def _refuse_if_stopping() -> None:
    """On a thread other than the main one, once the caller has been signalled, wait for the
    relays running to settle, until `_SETTLE_BY` at the latest, then raise `KeyboardInterrupt`
    unless the caller carried on. On the main thread, clear the stop instead."""
    if threading.current_thread() is threading.main_thread():
        _STOPPING.clear()
    elif _STOPPING.is_set():
        _RELAY_SETTLED.wait(max(0.0, _SETTLE_BY - time.monotonic()))
        if _STOPPING.is_set():
            raise KeyboardInterrupt(outside_text.own("the caller was signalled to stop, so no verifier starts"))


def _reap_on_signal(signum, frame):
    """Send the signal received to every live verifier group, those worker threads wait on
    included, so each runs its own handling of it, and SIGKILL any group still there
    `_SIGNAL_GRACE` seconds later. Then let the signal do what it did before: call the handler
    this one replaced (SIGINT's raises `KeyboardInterrupt`), or, under the default disposition,
    die by it. From the moment it arrives no worker thread starts a verifier until the handler
    replaced has run: if it returns, the workers carry on; if it raises, a worker refuses each
    verifier it reaches and kills one it had already started; under the default disposition, a
    worker refuses at once. A worker waits for that handler `_SIGNAL_GRACE + _SETTLE_SLACK`
    seconds from the signal at most, and refuses once they pass."""
    global _RELAYS_RUNNING, _SETTLE_BY
    prior = _PRIOR_HANDLERS.get(signum, signal.SIG_DFL)
    carried_on = False
    _SETTLE_BY = time.monotonic() + _SIGNAL_GRACE + _SETTLE_SLACK
    _RELAYS_RUNNING += 1
    if callable(prior):
        _RELAY_SETTLED.clear()
    _STOPPING.set()
    try:
        live = list(_LIVE_GROUPS.copy().values())
        for proc in live:
            _signal_group(proc.pid, signum)
        for proc in _await_groups(live, _SIGNAL_GRACE):
            _signal_group(proc.pid, signal.SIGKILL)
        if callable(prior):
            prior(signum, frame)
            carried_on = True
            return None
        signal.signal(signum, signal.SIG_DFL)
        os.kill(os.getpid(), signum)
        return None
    finally:
        _RELAYS_RUNNING -= 1
        if not _RELAYS_RUNNING:
            if carried_on:
                _STOPPING.clear()
            _RELAY_SETTLED.set()


def _install_reaper() -> None:
    """Put `_reap_on_signal` in front of SIGTERM, SIGINT and SIGHUP. Only the main thread may
    set a handler, and a worker thread's verifier is reached only from there, so this runs at
    import; off the main thread it does nothing. A signal that is ignored, or whose handler was
    not set from Python, is left as it is."""
    if not hasattr(os, "killpg"):
        return
    for name in ("SIGTERM", "SIGINT", "SIGHUP"):
        sig = getattr(signal, name, None)
        prior = signal.getsignal(sig) if sig is not None else None
        if prior is None or prior == signal.SIG_IGN:
            continue
        try:
            signal.signal(sig, _reap_on_signal)
        except (ValueError, OSError, RuntimeError):
            continue  # not the main thread
        _PRIOR_HANDLERS[sig] = prior


_install_reaper()


def _verifier_env(env: dict[str, str] | None = None) -> dict[str, str]:
    """The environment a verifier's process starts with: `env`, or this process's own, without
    `RED_DETAIL_ENV`. The file it names takes this run's reds alone, and a test that verifies a
    failing fixture of its own would otherwise append to it, however the test is run."""
    return {k: v for k, v in (os.environ if env is None else env).items() if k != RED_DETAIL_ENV}


def _run_in_group(cmd: str | list[str], timeout: float, cwd: Path) -> subprocess.CompletedProcess:
    """Run a verifier's command, a string under the shell, in its own session and return what
    `subprocess.run(..., capture_output=True, text=True)` would. On a timeout, or any exit
    that interrupts the wait, its whole process group is killed and reaped before the
    exception propagates: `subprocess.run` kills only the shell, so the shell's children ran on
    and loaded every verifier after them. While it runs, its group is in `_LIVE_GROUPS`, so a
    signal to the caller reaches it too, and a worker thread starts none once a signal has
    arrived: checked again once the group is listed, since the signal may land in between."""
    _refuse_if_stopping()
    with subprocess.Popen(cmd, shell=isinstance(cmd, str),  # nosec B602 - gated by allow_shell + provenance
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                          cwd=str(cwd), env=_verifier_env(), start_new_session=True) as proc:
        _LIVE_GROUPS[proc.pid] = proc
        try:
            _refuse_if_stopping()
            stdout, stderr = proc.communicate(timeout=timeout)
        except BaseException:
            _kill_group(proc)
            raise
        finally:
            _LIVE_GROUPS.pop(proc.pid, None)
    return subprocess.CompletedProcess(proc.args, proc.returncode, stdout, stderr)


def _run_eval(expr: str, timeout: int, cwd: Path, start: float) -> VerifierResult:
    """Graded verifier: `eval <command> --threshold <float>`.

    Shells to a configurable eval tool (promptfoo/deepeval/...), parses a numeric
    `score` from its JSON stdout, and passes only when score >= threshold. The
    tool is a soft dependency; tests stub it. For AI-output and qualitative ACs.
    """
    body = expr[len("eval"):].strip()
    m = re.search(r"--threshold\s+(\S+)\s*$", body)
    if not m:
        return VerifierResult(False, "eval", 2, "", "eval: expected `eval <command> --threshold <float>`", 0)
    try:
        threshold = float(m.group(1))
    except ValueError:
        return VerifierResult(False, "eval", 2, "", f"eval: non-numeric threshold {m.group(1)!r}", 0)
    command = body[:m.start()].strip()
    try:
        result = _run_in_group(command, timeout, cwd)  # project-authored AC verifier, trusted input (reference-verify.md trust boundary)
    except subprocess.TimeoutExpired:
        return VerifierResult(False, "eval", 124, "", "timeout", int((time.time() - start) * 1000))
    except FileNotFoundError as e:
        return VerifierResult(False, "eval", 127, "", str(e), int((time.time() - start) * 1000))
    duration = int((time.time() - start) * 1000)
    try:
        score = float(json.loads(result.stdout).get("score"))
    except (ValueError, TypeError, AttributeError, json.JSONDecodeError):
        return VerifierResult(False, "eval", result.returncode or 1, result.stdout[-4000:],
                              "eval: no numeric 'score' in the tool's JSON output", duration)
    ok = score >= threshold
    return VerifierResult(ok, "eval", 0 if ok else 1, result.stdout[-4000:],
                          f"score={score} threshold={threshold}", duration, score=score)


_SHELL_DISABLED_MSG = ("shell execution disabled (--no-shell, or the story, or a request it "
                       "delivers, is stamped Provenance: external, or no file here carries that "
                       "request) - the line was not run, and must not be run or "
                       "reworded by hand: report it as refused, since whether its text is trusted "
                       "is the operator's decision")


#: A test runner's line in its plain form: the words the command is built with, the one option that
#: names a test, and what its other words must be, each a path of the project's own.
_PLAIN = {
    "pytest": ({"-q", "-rfEs", "--verbosity=-1"}, "-k",
               re.compile(r"(?:.*/)?(?:test_[^/]*|[^/]*_test)\.py", re.S)),
    "go": ({"test"}, "-run", re.compile(r"\.(?:/.*)?")),
    "jest": (set(), "-t", re.compile(r".*\.[cm]?[jt]sx?")),
    "vitest": ({"run"}, "-t", re.compile(r".*\.[cm]?[jt]sx?")),
}


def _in_project(path: str) -> bool:
    """Whether `path`, as written, stays under the directory it is read from. A `..` anywhere is
    out: what stands before it may be a glob that matches nothing, or a link to elsewhere."""
    return not os.path.isabs(path) and os.pardir not in path.split(os.sep)


def _names_own_test(word: str, kind: str = "pytest") -> bool:
    """Whether `word`, a target of a test runner, names tests under the directory it is run from,
    and nothing a runner reads as an option. Given a folder, pytest also reads whatever documents
    the project's settings name and runs the examples in them, and a page or a brief holds a
    story's own words; given a path elsewhere, a runner obeys that folder's code and settings.
    What a runner may be pointed at is decided here alone, for a run, a batch and a collection.
    pytest imports any `.py` it is given, so its file must have a name it collects by default.
    Read as pytest reads it: the path is what stands before a `::` or a `[`."""
    paths = (word.split("::")[0], re.split(r"::|\[", word)[0]) if kind == "pytest" else (word,)
    return word[:1] not in ("-", "@") and all(
        _PLAIN[kind][2].fullmatch(path) and _in_project(path) for path in paths)


def _option_refusal(kind: str, argv: list[str]) -> str | None:
    """Why a runner's command may not run where no shell may, or None when it is in its plain form:
    tests of the project's own, and a name to choose among them. Any other option can name a
    program, a plugin, a configuration or a file to write or empty. Read from the arguments as
    built. A name that starts with a dash is refused, since a runner may read it as an option."""
    if kind in ("grep", "file"):
        paths = argv[argv.index("--") + 1:] if kind == "grep" else argv[-1:]
        away = next((p for p in paths if p.count("**") > 1 or not _in_project(p)), None)
        return away and (f"{away!r} is not read where shell execution is disabled: a {kind} line there "
                         f"names paths inside the project, with one `**` at most. " + _SHELL_DISABLED_MSG)
    if kind not in _PLAIN:
        return None
    built, chooser, _own = _PLAIN[kind]
    words, targets, options = iter(argv[1:]), 0, True
    for word in words:
        name, given_here, value = word.partition("=")
        if options and (word in built or (word == "--" and kind != "go")):
            options = word != "--"
        elif options and name == chooser and not (given_here and kind == "pytest"):
            value = value if given_here else next(words, "-")
            if value[:1] in ("-", "@"):
                return (f"the option {word} {value!r} is not run where shell execution is disabled. "
                        + _SHELL_DISABLED_MSG)
        elif not _names_own_test(word, kind):
            return (f"{word!r} is not run where shell execution is disabled: a {kind} line there "
                    f"names test files inside the project (for pytest test_*.py or *_test.py) and, with {chooser}, a test, and nothing "
                    f"else. " + _SHELL_DISABLED_MSG)
        else:
            targets += 1
    if kind == "pytest" and not targets:
        return ("a pytest line that names no test file is not run where shell execution is "
                "disabled. " + _SHELL_DISABLED_MSG)
    return None


def refusal(text: str, line: str, cwd=None, path: Path | None = None, *, allow_shell: bool = True,
            allow_external: bool = False) -> str | None:
    """Why `line`, a Verify line of the story `text`, may be neither run nor collected, or None. It is
    None for the project's own story, and else what `_option_refusal` says of its command. Asked
    wherever a story's line is run or its selector is looked up, since collecting a test file
    runs that file. `cwd` is the project, the working directory when None, and `path` the story's
    file, where there is one (`shell_allowed_for`)."""
    if shell_allowed_for(text, cwd or ".", path, allow_shell=allow_shell,
                         allow_external=allow_external):
        return None
    try:
        kind, argv = _build_command(line, cwd=cwd, globs=False)
    except ValueError:
        return None     # it builds no command, so there is nothing to run
    return _option_refusal(kind, argv) if isinstance(argv, list) else _SHELL_DISABLED_MSG


#: The portable name a committed Verify line gives the skill directory. A line is shared, so it
#: never holds one machine's install path; the path is supplied only when the line runs.
SKILL_PLACEHOLDER = "<skill>"


def _expand_skill_placeholder(command: str, skill_dir: Path | str) -> str:
    """`command` with every expandable skill placeholder replaced by `skill_dir`, quoted.

    It expands bare, inside double quotes and inside a command substitution, `$(...)`, which
    opens a fresh context even inside double quotes. It stays literal inside single quotes and
    inside ANSI-C quoting, `$'...'`, where a backslash escapes the next character, so a line
    can still search for the placeholder itself. Bare, the shell would otherwise read it as an
    input redirect from a file called `skill`. Each expansion is quoted for where it lands, so
    a directory holding a space, a quote, a backslash or a `$` reaches the command as one
    argument. Old-style backticks are not tracked, so a line that substitutes the placeholder
    writes `$(...)`.
    """
    bare = shlex.quote(str(skill_dir))
    in_dq = re.sub(r'([\\$`"])', r"\\\1", str(skill_dir))
    out: list[str] = []
    # "code" the top level and "cs" inside `$(` (both read the placeholder bare), "dq" inside
    # double quotes, "sq" inside single quotes, "ansi" inside `$'...'`.
    stack = ["code"]
    i, n = 0, len(command)
    while i < n:
        state, ch = stack[-1], command[i]
        if state in ("sq", "ansi"):
            if ch == "\\" and state == "ansi":
                out.append(command[i:i + 2])
                i += 2
                continue
            if ch == "'":
                stack.pop()
            out.append(ch)
            i += 1
            continue
        if command.startswith(SKILL_PLACEHOLDER, i):
            out.append(in_dq if state == "dq" else bare)
            i += len(SKILL_PLACEHOLDER)
            continue
        if ch == "\\":
            out.append(command[i:i + 2])
            i += 2
            continue
        if command.startswith("$(", i):
            stack.append("cs")
            out.append("$(")
            i += 2
            continue
        if state != "dq" and command.startswith("$'", i):
            stack.append("ansi")
            out.append("$'")
            i += 2
            continue
        if state == "dq":
            if ch == '"':
                stack.pop()
        elif ch == "'":
            stack.append("sq")
        elif ch == '"':
            stack.append("dq")
        elif ch == "(" and state == "cs":
            stack.append("cs")
        elif ch == ")" and state == "cs":
            stack.pop()
        out.append(ch)
        i += 1
    return "".join(out)


def run_verifier(expression: str, timeout: int, cwd: Path,
                 allow_shell: bool = True, allow_fallback: bool = False) -> VerifierResult:
    """Parse a verifier expression and execute it. `allow_shell=False` blocks the
    shell-backed verbs (shell/eval/http and the fallback) instead of running them - the
    technical control behind the documented trust boundary. `allow_fallback`
    re-enables the legacy unrecognised-head-as-shell behaviour."""
    expr = expression.strip()
    start = time.time()
    if expr.lower() == "eval" or expr.lower().startswith("eval "):
        if not allow_shell:
            return VerifierResult(False, "blocked", 2, "", _SHELL_DISABLED_MSG, 0)
        return _run_eval(expr, timeout, cwd, start)
    try:
        kind, cmd = _build_command(expr, allow_fallback=allow_fallback, cwd=cwd, globs=allow_shell)
    except ValueError as e:
        return VerifierResult(False, "invalid", 2, "", str(e), 0)

    # A string command runs under shell=True (shell/http/fallback verbs); block those
    # when shell execution is disabled rather than executing untrusted content.
    if not allow_shell:
        why = _SHELL_DISABLED_MSG if isinstance(cmd, str) else _option_refusal(kind, cmd)
        if why:
            return VerifierResult(False, "blocked", 2, "", why, 0)
        kind, cmd = _build_command(expr, allow_fallback=allow_fallback, cwd=cwd)
    if kind == "shell" and isinstance(cmd, str):
        # Expanded here, at run time only, so the artefact keeps the portable placeholder.
        cmd = _expand_skill_placeholder(cmd, sdlc_md.loaded_skill_dir())
    elif kind in _NODE_RUNNERS and isinstance(cmd, list):
        cmd = _node_runner_argv(cmd, cwd)

    try:
        result = _run_in_group(cmd, timeout, cwd)
        duration = int((time.time() - start) * 1000)
        stdout, stderr = result.stdout[-4000:], result.stderr[-4000:]
        # A clean exit that ran nothing is vacuous. So is a pytest run whose named
        # target no longer resolves: a deleted node exits 4, a -k pattern matching nothing
        # exits 5, and both mean the runner ran no tests, so the green they were meant to
        # renew proves nothing. Attributed as vacuous rather than a plain failure
        # because the remedy differs - re-point the Verify line at a test that exists, not
        # debug code that did not break. Scoped to pytest's documented no-collection codes so
        # a shell verb's own nonzero exit stays a plain failure it owns.
        unresolved = kind == "pytest" and result.returncode in (4, 5)
        vacuous = unresolved or (result.returncode == 0 and _ran_no_tests(kind, stdout, stderr))
        # An all-skipped run is vacuous for a different reason and takes a different remedy,
        # so it says so rather than telling the reader to re-point a Verify line that is fine.
        msg = (_SKIPPED_MSG if (vacuous and not unresolved
                                and _all_skipped(kind, stdout, stderr))
               else _VACUOUS_MSG)
        # A clean pytest run that skipped some of what it selected is not a pass either.
        skips = ("" if vacuous or result.returncode or kind != "pytest"
                 else _pytest_partial_skips(result.stdout, result.stderr, cwd))
        if skips:
            stderr = f"{skips}\n{stderr}".strip()
        return VerifierResult(
            ok=(result.returncode == 0 and not vacuous and not skips),
            kind=kind,
            exit_code=result.returncode,
            stdout=stdout,
            stderr=(f"{stderr}\n{msg}".strip() if vacuous else stderr),
            duration_ms=duration,
            vacuous=vacuous,
            partly_skipped=bool(skips),
        )
    except subprocess.TimeoutExpired:
        duration = int((time.time() - start) * 1000)
        return VerifierResult(False, kind, 124, "", "timeout", duration)
    except FileNotFoundError as e:
        duration = int((time.time() - start) * 1000)
        return VerifierResult(False, kind, 127, "", str(e), duration)


# DSL verbs the verifier recognises; anything else falls through to `shell` (and may be a
# mis-written runner invocation - the 0/7 class). `manual`/`manually` are handled upstream.
_DSL_VERBS = {"pytest", "jest", "vitest", "go", "file", "grep", "http", "shell",
              "manual", "manually"}


def parse_refusal(expression: str) -> str | None:
    """The message `run_verifier` refuses `expression` with as an invalid verifier, or None for
    one it accepts: a `manual` marker, `eval`, or anything `_build_command` translates. Parsed as
    `verify_ac.py run` parses it, with no shell fallback, and nothing is executed, so the grooming
    gate asks this one parser rather than a second one."""
    expr = (expression or "").strip()
    if _is_manual(expr) or expr.lower() == "eval" or expr.lower().startswith("eval "):
        return None
    try:
        _build_command(expr, globs=False)
    except ValueError as e:
        return str(e)
    return None


def lint_verifier(expr: str) -> str | None:
    """Flag a Verify expression that would fall through to `shell` but looks like a
    mis-written runner invocation - the drift that silently fails at verify time
    (US0001 was 0/7). Advisory: returns a nudge to the DSL, or None when the expression is
    a legitimate DSL verb or a deliberate shell command."""
    head = (expr.split(None, 1)[0].lower() if expr.split() else "")
    if head in _DSL_VERBS:
        return None
    low = expr.lower()
    if head in {"npm", "npx", "yarn", "pnpm"}:
        return "use the `jest <pattern>` / `pytest <node>` verb, not a raw package-manager call"
    if head == "curl" or " returns " in low:
        return "use `http METHOD URL -- <jq>` for a service AC (or `manual` if no runner can run it)"
    if head in {"psql", "docker", "docker-compose"}:
        return "needs a live service - author as `http`, or mark `manual` if it cannot run here"
    return None


# A verifier that only reads prose. Kept beside the DSL verbs it names, so a new
# text-reading verb cannot be added without meeting this list.
_PROSE_VERBS = {"grep", "file"}
#: Statuses at which a criterion is still being AUTHORED. Past these the story has
#: shipped and a retrospective refusal helps nobody - it is the writing moment this
#: guard exists to interrupt.
# The lint's "still being authored" test used to be an ENUMERATED set, {"draft", "ready"}, so a
# bug - which sits at Open for its whole delivery and never passes through either - was never
# linted at all, and a story at In Progress or Blocked slipped past the same way. The rule is
# derived from the status vocabulary instead: an artefact is being authored until it reaches a
# terminal status for its type, and the terminal sets live in one place (`sdlc_md.TERMINAL_STATUS`).
def _still_authoring(artefact_id: str, raw_status: str | None) -> bool:
    """True while the artefact's status is NON-TERMINAL for its type - the window in which a
    criterion is written and a stacked or markdown-only verifier can still be repaired.

    The type comes from the id prefix (`US` story, `BG` bug), the status is canonicalised
    through the type's vocabulary so a decorated line (`Done (v5.0.1)`) still reads as terminal,
    and an unrecognised status counts as authoring: refusing a stacked verifier on an artefact
    whose status nobody can read is the safer error."""
    type_ = {"US": "story", "BG": "bug"}.get(artefact_id[:2].upper())
    if type_ is None:
        return True
    canon = sdlc_md.canonical_status(raw_status, sdlc_md.STATUS_VOCAB.get(type_, []))
    if canon is None:
        return True
    return not sdlc_md.is_terminal_status(type_, canon)


#: The leading `grep` flags the verb reads as flags. `--` ends them, so `grep -- -x f` searches
#: for `-x`. Any other leading dash token is the pattern only when it is followed by exactly one
#: path (`grep -Ran notes.md`); followed by a pattern and a path (`grep -n PAT f`) it is an
#: unknown flag and is refused, since taking it as the pattern would let the line pass on the
#: flag's own text. Once `-e` has named the pattern, a dash token among the paths is refused
#: unless `--` precedes it (`grep -e foo -- -x`). `-E` is the engine's own default, `-q`, `-r`
#: and `-R` are what the verb already runs, and `-i` is passed on to the engine.
_GREP_NOOP_FLAGS = frozenset({"-E", "-q", "-r", "-R"})
_GREP_SHELL_OPERATORS = frozenset({"&&", "||", ";", "|", "&", ">", ">>", "<", "2>", "2>&1"})
#: A path token carrying one of these characters is refused too: `f;` or `f&&` is a path with an
#: operator glued on, which the engine would treat as a missing path and tolerate.
_GREP_OPERATOR_CHARS = frozenset("&;|<>")


def _grep_operands(args: list[str]) -> tuple[list[str], list[str], bool]:
    """Split a `grep` verb's tokens into (patterns, paths, ignore_case).

    Leading known flags are consumed; `--` ends the flags; `-e <pattern>` names a pattern, and
    with no `-e` the first operand left is the pattern. Raises ValueError for a leading dash
    token the verb does not know when two or more operands follow it, as it is then a flag; for a
    dash token among the paths after `-e` named the pattern and no `--` came first; when
    no pattern or no path is left; or when a path token is, or contains, a shell operator: the verb
    runs as an argv list, so `&&` would reach the engine as a path, and `rg -q` exits 0 on a match
    in the paths it can read.
    """
    patterns: list[str] = []
    ignore_case = False
    dashed = False
    i = 0
    while i < len(args):
        tok = args[i]
        if tok in _GREP_NOOP_FLAGS:
            i += 1
        elif tok == "-i":
            ignore_case = True
            i += 1
        elif tok == "-e":
            if i + 1 >= len(args):
                raise ValueError(outside_text.own("grep: -e needs a pattern"))
            patterns.append(args[i + 1])
            i += 2
        elif tok == "--":
            i += 1
            dashed = True
            break
        else:
            break
    rest = args[i:]
    if not patterns:
        if not rest:
            raise ValueError(outside_text.own("grep: expected <regex> <path>"))
        if rest[0].startswith("-") and len(rest) >= 3 and not dashed:
            raise ValueError(
                outside_text.own(
                        "grep: {value} is a flag the grep verb does not read; write the pattern "
                        "after `--` or give it with -e if it starts with a dash",
                        value=repr(rest[0])))
        patterns, rest = [rest[0]], rest[1:]
    elif not dashed:
        flag = next((t for t in rest if t.startswith("-")), None)
        if flag is not None:
            raise ValueError(
                outside_text.own(
                        "grep: {flag} after -e is a flag the grep verb does not read; write `--` "
                        "before a path that starts with a dash",
                        flag=repr(flag)))
    if not rest:
        raise ValueError(outside_text.own("grep: expected <regex> <path>"))
    ops = [t for t in rest if t in _GREP_SHELL_OPERATORS or _GREP_OPERATOR_CHARS & set(t)]
    if ops:
        raise ValueError(
            outside_text.own(
                    "grep: {value} is a shell operator the grep verb cannot run (it takes one "
                    "pattern and its paths); use one `grep` per Verify line or prefix `shell`",
                    value=repr(ops[0])))
    return patterns, rest, ignore_case


def _verifier_targets(expr: str) -> list[str]:
    """The paths a `grep`/`file` expression names, using the DSL's OWN operand split.

    `_build_command` and this function both split through `_grep_operands`, so a flag the verb
    reads is never counted as a path here. Splitting flags out separately would be a second
    parse that disagrees with the runner, which is how one earlier version of this guard was
    defeated. Used as the fallback when `_build_command` cannot parse.
    """
    parts = expr.split(None, 1)
    head = parts[0].lower() if parts else ""
    tail = parts[1] if len(parts) > 1 else ""
    if not tail:
        return []
    if head == "file":
        return [tail.strip('"\'')]
    if head == "grep":
        try:
            args = shlex.split(tail)
        except ValueError:
            return []
        try:
            return _grep_operands(args)[1]
        except ValueError:
            return args[1:]
    return []


def _is_markdown(path) -> bool:
    """The ONE place this project decides whether a path is markdown.

    It was decided in two places - once while walking a directory and once while judging the
    result - and the two disagreed on case, so a mutant dropping the walk's `.lower()` flipped
    a real verdict while every test stayed green. Two implementations of one rule is the exact
    defect this whole guard exists to catch, and it had taken up residence inside it.

    A file under an `sdlc-studio/reviews/verdicts/` directory counts as markdown too, whatever
    its suffix. Those are the verdict files a review brief issues under that directory, saved as
    `.txt`: a reviewer's prose, so a grep over them proves only that a sentence was written.
    The rule is the directory, not the suffix, so a `.txt` anywhere else is still not prose.
    `revert_targets` reads this predicate as well, so a declared verdict file is filed as docs.
    """
    text = str(path).replace("\\", "/")
    if text.lower().endswith(".md"):
        return True
    parents = text.split("/")[:-1]
    return any(parents[i:i + 3] == ["sdlc-studio", "reviews", "verdicts"]
               for i in range(len(parents)))


def _reads_a_non_markdown_file(targets: list[str], cwd) -> bool:
    """Can we DEMONSTRATE that the grep runner reads at least one non-markdown file?

    The burden is deliberately inverted, and this is the fifth version of this logic. Every
    previous one tried to enumerate what the runner reads and was beaten by a case it had not
    thought of: a directory glob, a flag as the pattern, a bare directory, hidden and
    symlinked files, `rg --files` listing a file `rg` cannot open, and `rg --files` exiting 2
    on one unreadable subdirectory. Enumeration has now failed five times, so it is no longer
    the thing being trusted.

    A verifier is treated as prose-only unless a non-markdown file it reads can be POINTED AT.
    Every uncertainty therefore refuses rather than allows: rg missing, rg erroring, a file
    listed but unreadable, a symlink `grep -r` will not follow. The cost of a false refusal is
    one author writing `manual`; the cost of a false allowance is a criterion verified by a
    sentence, which this project has already published four times.
    """
    for t in targets:
        p = Path(t) if Path(t).is_absolute() or cwd is None else Path(cwd) / t
        if not p.exists():
            # EQUIVALENT to omitting this: a missing path is neither a file nor a directory,
            # so the two checks below skip it anyway. Kept because it states the reason - the
            # runner warns and carries on, so an unread operand proves nothing - and recorded
            # as equivalent rather than claimed as covered.
            continue
        if p.is_file():
            # A file named on the command line IS read, symlink or not, by both runners.
            if not _is_markdown(p) and os.access(p, os.R_OK):
                return True
            continue
        if not p.is_dir():
            continue
        for f in _runner_candidates(p):
            if _is_markdown(f):
                continue
            if not os.access(f, os.R_OK):
                continue  # listed, but the runner cannot open it - it reads nothing here
            if f.is_symlink():
                # NEITHER runner follows a symlink discovered during a walk: rg does not
                # follow by default, and `grep -r` follows only paths named on the command
                # line. An earlier draft excluded it only when rg was absent, which had the
                # condition backwards and left the escape open with rg present.
                continue
            return True
    return False


def _runner_candidates(directory: Path):
    """Files under `directory` that the runner MIGHT read. Deliberately over-inclusive in the
    safe direction: every caller must still prove a candidate is readable and non-markdown.

    `rg --files` when rg is present and succeeds. Note what that set is NOT: it is what rg
    LISTS, not what rg can OPEN, and it exits 2 if any part of the tree errors. Both were
    escapes. Here a failure yields the plain walk, and because the caller has to prove
    readability anyway, an over-broad candidate set cannot create a false allowance.
    """
    if shutil.which("rg"):
        # rg IS the runner here, and it skips hidden and ignored files. If `rg --files`
        # cannot tell us what it would list - it exits 2 when any part of the tree errors,
        # e.g. one unreadable subdirectory - then we know NOTHING, and falling back to a
        # plain walk would silently reinstate exactly the hidden files rg refuses to read.
        # That fallback was the escape. No candidates means no demonstration, which refuses.
        try:
            cp = subprocess.run(["rg", "--files", str(directory)],
                                capture_output=True, text=True, timeout=30)
            if cp.returncode == 0:
                return sorted(Path(line) for line in cp.stdout.splitlines() if line.strip())
        except (OSError, subprocess.SubprocessError):
            pass
        return []
    # Without rg the runner is `grep -rqE`, which does read hidden and ignored files.
    try:
        return sorted(f for f in directory.rglob("*") if f.is_file())
    except OSError:
        return []


def lint_markdown_evidence(expr: str, cwd=None) -> str | None:
    """REFUSAL: a `grep`/`file` verifier whose every target is markdown proves that
    somebody wrote a sentence, not that the behaviour exists.

    This is the only lint here that refuses rather than advises, because the class has
    already shipped past a human review. US0310 declared four criteria about a guard's
    behaviour and verified them with four `grep`s over the two reference documents the
    same author was editing (`grep "window" reference-sprint.md` was one). All four
    passed, none touched the guard, and the sprint published a verified count four
    higher than its evidence supported. The verifier is self-confirming by construction:
    the author writes the line and the search for it in one sitting, so it is true of
    the line just written and silent about the code.

    Note what is NOT refused. A criterion genuinely ABOUT documentation is legitimate
    and says `manual`, which puts it in the manual count where a reader can weigh it,
    rather than in the passing count where it is indistinguishable from a test. A mixed
    expression that also searches a non-markdown path is left alone: it can discriminate,
    and narrowing it further is a judgement this check has no basis to make.

    The verdict takes the FILES ACTUALLY READ where they resolve, and the tokens as written
    where they do not. Judging only what was written let three expressions through - a
    directory glob, a flag mistaken for the pattern, and a bare recursive directory - and the
    first version of this guard called that difference equivalent in a docstring, which was
    false. Neither reading is sufficient alone: the resolved one depends on the filesystem
    the lint runs on, the written one cannot see where a glob points.

    Still NOT closed, deliberately: a `shell`-prefixed grep bypasses this entirely, because
    `shell` is the documented escape hatch, and an expression whose resolved files are a mix
    of markdown and code is allowed by the same all-or-nothing rule stated above. Both are
    disclosed on BG0264 as well, because a residual named only in a docstring is a residual
    the next author will not read.
    """
    head = (expr.split(None, 1)[0].lower() if expr.split() else "")
    if head not in _PROSE_VERBS:
        return None
    targets = _verifier_targets(expr) if head == "grep" else [expr.split(None, 1)[1].strip('"\'')]
    if head == "grep":
        try:
            kind, argv = _build_command(expr, cwd=cwd)
            if kind == "grep" and isinstance(argv, list) and "--" in argv:
                targets = argv[argv.index("--") + 1:]
        except ValueError:
            pass
    if _reads_a_non_markdown_file(targets, cwd):
        return None
    return ("this verifier reads nothing but prose, so it proves someone wrote a sentence, "
            "not that the behaviour exists - the shape that passed four US0310 criteria "
            "against prose asserting their opposite. Verify the behaviour (`pytest`/`shell`), "
            "or say `manual` if the criterion really is about the document")


def lint_stacked_verifiers(block: "ACBlock") -> str | None:
    """REFUSAL: an AC block carrying more than one `Verify:` line.

    `run` executes every line and passes the criterion only when all pass, so a stacked
    block is judged honestly. Everything else keyed on a criterion's selector - the stamp check,
    conformance, selector resolution, coverage, duplicate grouping - reads the FIRST line alone,
    so the later lines are evidence those tools never see. A criterion that needs two checks is
    two criteria while it is being authored, and saying so costs one heading.
    """
    if not block.extra_verifiers:
        return None
    n = len(block.extra_verifiers)
    return (f"{n} further `Verify:` line(s) in this block: "
            f"{'; '.join(repr(v) for v in block.extra_verifiers)}. `run` executes them, but the "
            f"stamp, conformance and selector checks read only the first line. A criterion "
            f"needing two checks is two criteria - split the block")


#: The key that arms the whole-suite refusal. Off by default: the lint only warns.
WHOLE_SUITE_KEY = "quality.refuse_whole_suite_verify"
#: A line that records why a Verify line's subject really is the whole suite, in the same
#: criterion and after the Verify line: `- **Whole-suite:** <reason>`.
WHOLE_SUITE_ESCAPE_RE = re.compile(r"^\s*-?\s*\*\*Whole-suite:\*\*\s*(.*?)\s*$", re.IGNORECASE)
_WHOLE_SUITE_NARROWER = {
    "pytest": "name a pytest node id (`pytest path/test_x.py::Class::test_name`) or select with `-k`",
    "vitest": "name the file and the test (`vitest <file> -t \"name\"`)",
    "playwright": "name the spec or select with `--grep` (`shell npx playwright test --grep @tag`)",
    "npm": "run one file and one test directly (`vitest <file> -t \"name\"`, or a pytest node id)",
}


def lint_whole_suite(expr: str) -> str | None:
    """Advice: a Verify line that runs a whole suite - `npm test`, `npx vitest run` with no file
    or `-t`, `npx playwright test` with no spec or `--grep`, or a pytest module with no node id
    or `-k` - when it should run the one test the criterion is about. Returns the narrower form
    to use, or None for a line that is already narrow or runs something else.

    Whether the line is judged at all is the caller's decision: only a story still being
    authored is, so a closed story is never rewritten or refused."""
    try:
        toks = shlex.split(expr)
    except ValueError:
        return None
    if toks and toks[0].lower() == "shell":
        toks = toks[1:]
    while toks and "=" in toks[0] and not toks[0].startswith("-"):
        toks = toks[1:]            # leading VAR=value assignments
    if toks[:1] and toks[0] in ("npx", "pnpm", "yarn"):
        if toks[0] != "npx" and toks[1:2] in (["test"], ["run"]):
            toks = ["npm"] + toks[1:]
        else:
            toks = toks[1:]
    if toks[:3] == ["python", "-m", "pytest"] or toks[:3] == ["python3", "-m", "pytest"]:
        toks = toks[2:]
    if not toks:
        return None
    head, rest = toks[0], toks[1:]
    if any(t in ("&&", "||", ";", "|") for t in rest):
        return None                # a compound line is a judgement this check cannot make
    positional = [t for t in rest if not t.startswith("-")]
    if head == "pytest":
        if any("::" in t for t in rest) or "-k" in rest or any(t.startswith("-k") for t in rest):
            return None
        kind = "pytest"
    elif head in ("vitest", "jest"):
        if rest[:1] != ["run"] and head == "vitest" and rest:
            return None
        names = [t for t in rest if t in ("-t", "--testNamePattern") or t.startswith("--testNamePattern=")]
        if names or [t for t in positional if t != "run"]:
            return None
        kind = "vitest"
    elif head == "playwright":
        if rest[:1] != ["test"]:
            return None
        if any(t in ("--grep", "-g") or t.startswith("--grep=") for t in rest) or positional[1:]:
            return None
        kind = "playwright"
    elif head == "npm" and (rest[:1] in (["test"], ["t"]) or rest[:2] == ["run", "test"]):
        if "--" in rest:
            return None
        kind = "npm"
    else:
        return None
    return (f"this line runs a whole suite, so any failure anywhere fails the criterion and a run "
            f"costs the whole suite: {_WHOLE_SUITE_NARROWER[kind]}. If the whole suite really is "
            f"the subject, add `- **Whole-suite:** <why>` under the Verify line")


def whole_suite_refused(repo_root: Path | str) -> bool:
    """Is the whole-suite refusal armed? `quality.refuse_whole_suite_verify` in the project's
    `.config.yaml`, default false. Only a real boolean arms it; anything else warns on stderr
    and leaves the lint advisory, since a typo must not turn into a refusal."""
    val = sdlc_md.project_override(repo_root, WHOLE_SUITE_KEY, False)
    if isinstance(val, bool):
        return val
    outside_text.tell(
        "warning: {whole_suite_key}: {val} is not true or false; whole-suite Verify lines stay "
        "advisory (set the key to a boolean to change it)",
        whole_suite_key=outside_text.trusted(WHOLE_SUITE_KEY, "word"),
        val=repr(val),
        to=sys.stderr)
    return False


def whole_suite_escape(lines: list[str], idx: int) -> str | None:
    """The reason recorded for the Verify line at `lines[idx]`: the text of a `Whole-suite:`
    line after it and before the next Verify line or heading. None when there is no such line;
    an empty string when the line names no reason."""
    for line in lines[idx + 1:]:
        if VERIFY_RE.match(line) or line.lstrip().startswith("#"):
            return None
        m = WHOLE_SUITE_ESCAPE_RE.match(line)
        if m:
            return m.group(1)
    return None


#: The keys that arm the live-identifier refusal: the project's own pattern list, and the switch.
LIVE_ID_PATTERNS_KEY = "quality.live_identifier_patterns"
LIVE_ID_KEY = "quality.refuse_live_identifiers"
_TEST_FILE_RE = re.compile(r"\.(?:py|[cm]?[jt]sx?)$")


def live_identifier_patterns(repo_root: Path | str) -> list["re.Pattern[str]"]:
    """The project's forbidden live-identifier patterns, compiled. Empty when the project
    supplies none, which is the default and leaves the lint off. A pattern that is not a valid
    regular expression warns on stderr and is skipped, so a typo never turns into a refusal."""
    raw = sdlc_md.project_override(repo_root, LIVE_ID_PATTERNS_KEY, [])
    if not isinstance(raw, list):
        return []
    out = []
    for item in raw:
        try:
            out.append(re.compile(str(item)))
        except re.error as exc:
            outside_text.tell(
                "warning: {live_id_patterns_key}: {item} is not a regular expression ({exc}); "
                "skipped",
                live_id_patterns_key=outside_text.trusted(LIVE_ID_PATTERNS_KEY, "word"),
                item=repr(item),
                exc=exc,
                to=sys.stderr)
    return out


def live_identifier_refused(repo_root: Path | str) -> bool:
    """Is the live-identifier refusal armed? `quality.refuse_live_identifiers` in the project's
    `.config.yaml`, default false; only a real boolean arms it."""
    val = sdlc_md.project_override(repo_root, LIVE_ID_KEY, False)
    if isinstance(val, bool):
        return val
    outside_text.tell(
        "warning: {live_id_key}: {val} is not true or false; live identifiers stay advisory (set "
        "the key to a boolean to change it)",
        live_id_key=outside_text.trusted(LIVE_ID_KEY, "word"),
        val=repr(val),
        to=sys.stderr)
    return False


def lint_live_identifiers(expr: str, repo_root: Path | str,
                          patterns: list["re.Pattern[str]"]) -> list[str]:
    """Each `<file>:<line>` hit, with its pattern, where the test file a Verify line names
    matches a forbidden live-identifier pattern. Empty when there are no patterns, the line names
    no readable test file, or the file names only fixtures."""
    if not patterns:
        return []
    try:
        toks = shlex.split(expr)
    except ValueError:
        return []
    root = Path(repo_root).resolve()
    hits: list[str] = []
    for tok in toks:
        name = tok.split("::", 1)[0]
        if not _TEST_FILE_RE.search(name):
            continue
        path = (root / name).resolve()
        if root not in path.parents or not path.is_file():
            continue
        for lineno, line in enumerate(sdlc_md.read_text_safe(path).splitlines(), 1):
            for pat in patterns:
                if pat.search(line):
                    hits.append(f"{name}:{lineno} matches {pat.pattern!r}")
    return hits


#: Verbs whose selector can be resolved by COLLECTION - asking the runner what a selector
#: would select, without executing a single test body.
_COLLECTABLE = {"pytest"}


#: Per-file collection cache, keyed by (resolved test file, cwd). Collecting a file imports
#: it once; every selector into that file is then answered in-process. This is what keeps the
#: check cheap enough to run on the whole workspace: without it, conformance spawned one
#: `pytest --collect-only` per stamped AC - 306 of them - and turned an 8s gate into 81s.
_COLLECT_CACHE: dict = {}

#: The collections a `_SideBySideCollection` has queued and not yet closed, keyed as
#: `_COLLECT_CACHE` is, each a future of the worker collecting that file.
_COLLECT_PENDING: dict = {}


def _collect_nodes(test_file: str, cwd=None) -> list[str] | None:
    """Every node id `pytest` collects from `test_file`, or None if the file itself will not
    collect (a syntax error, a missing import). Cached per (file, cwd). A file a
    `_SideBySideCollection` has queued is waited for, then read from the cache; one whose
    collection raised is collected here."""
    key = (test_file, str(cwd) if cwd else None)
    pending = _COLLECT_PENDING.get(key)
    if pending is not None:
        from concurrent.futures import wait  # noqa: PLC0415 - needed only while one is queued
        wait([pending])
    if key in _COLLECT_CACHE:
        return _COLLECT_CACHE[key]
    result = _collect_fresh(test_file, cwd)
    _COLLECT_CACHE[key] = result
    return result


def _collect_fresh(test_file: str, cwd=None) -> list[str] | None:
    """One `pytest --collect-only -q test_file` in its own process, read by `_collected_nodes`;
    None when it cannot start or runs past `COLLECT_TIMEOUT`. Uncached: `_collect_nodes` caches."""
    if test_file[:1] in ("-", "@"):     # an option, for any story: it names no file
        return None
    try:
        cp = subprocess.run(["pytest", "--collect-only", "-q", test_file],
                            capture_output=True, text=True, timeout=COLLECT_TIMEOUT,
                            cwd=str(cwd) if cwd else None)
    except (OSError, subprocess.SubprocessError):
        return None
    return _collected_nodes(cp.returncode, cp.stdout)


#: The seconds one `pytest --collect-only` may take before its file reads as not collecting.
COLLECT_TIMEOUT = 120


def _collected_nodes(returncode: int, stdout: str) -> list[str] | None:
    """The node ids one `pytest --collect-only -q` run lists, or None when it exited other than
    0 (collected) or 5 (collected nothing)."""
    if returncode not in (0, 5):
        return None
    # -q collect lists one node id per line, then a blank line and a summary.
    return [ln.strip() for ln in stdout.splitlines() if "::" in ln and not ln.startswith(" ")]


def pytest_launcher() -> tuple[list[str], str] | None:
    """`(interpreter argv, script)` for the `pytest` on PATH, when it is a Python script whose
    first line names its interpreter as an absolute path to a `python` with at most one argument,
    or as `env python...` with nothing after the name; None for any other `pytest` (a binary, a
    shell shim, no `pytest` at all), which a `CollectionServer` cannot stand in for."""
    script = shutil.which("pytest")
    if not script:
        return None
    try:
        with open(script, "rb") as fh:
            first = fh.readline(512)
        words = first[2:].decode("utf-8").split() if first.startswith(b"#!") else []
    except (OSError, UnicodeDecodeError):
        return None
    if len(words) == 2 and os.path.basename(words[0]) == "env":
        found = shutil.which(words[1])
        argv = [found] if found else []
    elif words and os.path.isabs(words[0]) and len(words) <= 2:
        argv = words
    else:
        argv = []
    if not argv or not re.fullmatch(r"python[\d.]*", os.path.basename(argv[0])):
        return None
    return argv, script


#: The program a `CollectionServer` runs under the `pytest` script's own interpreter. It imports,
#: once, the modules every pytest session imports before it collects: pytest, its own plugin
#: modules and `pdb` (which `_pytest.debugging` imports as it configures). An installed `pytest11`
#: plugin is left for each child to import: pytest marks such a module for assertion rewriting,
#: and one already imported draws PytestAssertRewriteWarning, which a project's
#: `filterwarnings = error` turns into a failed collection. Then for each requested
#: file it forks a child that runs the `pytest` script itself as a fresh
#: `pytest --collect-only -q <file>` would: the same argv, working directory and environment,
#: `sys.path[0]` the script's directory, standard input empty and standard error discarded, the
#: exit status Python gives the script's `SystemExit`. A child still running at the request's
#: timeout is killed and reported with no status. Written to run under Python 3.5 or later.
_COLLECT_SERVER = r"""
import json, os, runpy, select, signal, sys, time, traceback
script = sys.argv[1]
if not getattr(sys.flags, "safe_path", False):
    sys.path[0] = os.path.dirname(os.path.realpath(script))
import importlib
import pytest  # noqa: F401 - imported once, so each child starts with it
try:
    from _pytest.config import default_plugins, essential_plugins
except ImportError:
    default_plugins = essential_plugins = ()
modules = ["_pytest." + name for name in (*essential_plugins, *default_plugins)]
modules.append("pdb")   # `_pytest.debugging` imports it as each session is configured
for module in modules:
    try:
        importlib.import_module(module)
    except Exception:
        pass
requests, replies = sys.stdin, sys.stdout
for line in requests:
    req = json.loads(line)
    sys.stdout.flush()
    r, w = os.pipe()
    pid = os.fork()
    if pid == 0:
        os.close(r)
        null = os.open(os.devnull, os.O_RDWR)
        os.dup2(null, 0)
        os.dup2(w, 1)
        os.dup2(null, 2)
        sys.argv = [script, "--collect-only", "-q", req["file"]]
        code = 0
        try:
            runpy.run_path(script, run_name="__main__")
        except SystemExit as exc:
            code = exc.code
        except BaseException:
            traceback.print_exc()
            code = 1
        if code is None:
            code = 0
        elif not isinstance(code, int):
            print(code, file=sys.stderr)
            code = 1
        try:
            sys.stdout.flush()
            sys.stderr.flush()
        finally:
            os._exit(code & 0xFF)
    os.close(w)
    out, deadline, timed_out = [], time.monotonic() + req["timeout"], False
    while True:
        left = deadline - time.monotonic()
        if left <= 0 or not select.select([r], [], [], left)[0]:
            timed_out = True
            os.kill(pid, signal.SIGKILL)
            break
        chunk = os.read(r, 65536)
        if not chunk:
            break
        out.append(chunk)
    os.close(r)
    status = os.waitpid(pid, 0)[1]
    if timed_out:
        rc = None
    elif os.WIFSIGNALED(status):
        rc = -os.WTERMSIG(status)
    else:
        rc = os.WEXITSTATUS(status)
    replies.write(json.dumps({"rc": rc, "out": b"".join(out).decode("latin-1")}) + "\n")
    replies.flush()
"""


class CollectionServer:
    """A process that answers `_collect_nodes` for one working directory faster than a fresh
    `pytest` per file: it imports pytest once and forks a child per file (`_COLLECT_SERVER`). Each
    answer is read as `_collect_nodes` reads its own run (`_collected_nodes`, the output decoded as
    `subprocess.run(text=True)` decodes it) and stored in `_COLLECT_CACHE` under the key
    `_collect_nodes` uses. Its children run under the environment the server started with. A
    server that stops answering is not asked again, and its file is collected in a process of
    its own (`_collect_fresh`), as `_collect_nodes` collects it."""

    def __init__(self, cwd, launcher: tuple[list[str], str]) -> None:
        argv, script = launcher
        self.cwd = cwd
        self._proc = subprocess.Popen([*argv, "-c", _COLLECT_SERVER, script],
                                      stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                      stderr=subprocess.DEVNULL, cwd=str(cwd))

    @classmethod
    def start(cls, cwd) -> "CollectionServer | None":
        """A server for `cwd`, or None where none can stand in for `pytest`: no `os.fork`, or a
        `pytest` that `pytest_launcher` cannot run."""
        launcher = pytest_launcher() if hasattr(os, "fork") else None
        if launcher is None:
            return None
        try:
            return cls(cwd, launcher)
        except OSError:
            return None

    def collect(self, test_file: str) -> list[str] | None:
        """`_collect_nodes(test_file, self.cwd)`, answered by this server where it can be."""
        key = (test_file, str(self.cwd) if self.cwd else None)
        if key in _COLLECT_CACHE:
            return _COLLECT_CACHE[key]
        reply = None
        if self._proc is not None:
            try:
                self._proc.stdin.write((json.dumps({"file": test_file,
                                                    "timeout": COLLECT_TIMEOUT}) + "\n").encode())
                self._proc.stdin.flush()
                line = self._proc.stdout.readline()
                reply = json.loads(line) if line else None
            except (OSError, ValueError):
                reply = None
            if reply is None:
                self.close()
        if reply is None:
            result = _collect_fresh(test_file, self.cwd)
            _COLLECT_CACHE[key] = result
            return result
        result = None
        if reply["rc"] is not None:
            import locale  # noqa: PLC0415 - the codec `subprocess.run(text=True)` reads with
            raw = reply["out"].encode("latin-1")
            stdout = raw.decode(locale.getpreferredencoding(False))
            result = _collected_nodes(reply["rc"], stdout.replace("\r\n", "\n").replace("\r", "\n"))
        _COLLECT_CACHE[key] = result
        return result

    def close(self) -> None:
        """Stop the server; a later `collect` runs a process of its own (`_collect_fresh`)."""
        proc, self._proc = self._proc, None
        if proc is None:
            return
        with contextlib.suppress(OSError):
            proc.stdin.close()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        with contextlib.suppress(OSError):
            proc.stdout.close()


def _selector_target(expr: str, cwd=None) -> tuple[str | None, str | None]:
    """`(node address, test file)` for a selector, or `(None, None)`.

    THE ONE TARGET PARSER. `selector_resolves`, `selector_near_miss` and the write-time guard all
    need to know what a selector points at, and they answered it separately with predicates that
    had already drifted - one arm tested `.endswith(".py")` and another did not, so the two
    disagreed about a bare-file target. A fourth copy would make the divergence AC4 exists to
    prevent more likely, not less.
    """
    try:
        _kind, argv = _build_command(expr, cwd=cwd)
    except Exception:  # noqa: BLE001 - never raise out of a classifier
        return (None, None)
    if not isinstance(argv, list):
        return (None, None)   # a shell-backed verb: a string, not an argv list
    # `--junitxml=x.py` or `--debug=x::y` is an option, which a collection would act on, and no file
    target = next((a for a in argv[1:] if a[:1] not in ("-", "@")
                   and ("::" in a or a.endswith(".py"))), None)
    if target is None:
        return (None, None)
    return (target, target.split("::", 1)[0])


def selector_target_file(expr: str, cwd=None) -> str | None:
    """The test FILE a selector points at, or None when it names none this way."""
    return _selector_target(expr, cwd)[1]


def selector_collected(expr: str, cwd=None) -> bool:
    """Did the selector's target file yield a NODE LIST?

    The discriminator the write-time guard needs, and the one `selector_resolves` collapses. That
    predicate answers False for three different facts: a node absent from a file that listed its
    nodes (a typo), a file that does not exist, and a file that exists but will not collect - a
    missing import, a syntax error, a project whose dependencies are not installed. Only the first
    is a mistake the author can fix by reading the file, and only the first may be refused at
    write time; treating the third as a typo would refuse every selector in a fresh clone and tell
    the author their test does not exist while it sits on disk.
    """
    _node, test_file = _selector_target(expr, cwd)
    return test_file is not None and _collect_nodes(test_file, cwd) is not None


def selector_resolves(expr: str, cwd=None) -> bool | None:
    """Does this verifier's selector still select anything? None when unanswerable.

    Resolution is decided by COLLECTION, not execution, and the collected node list is CACHED
    per test file, so the whole workspace costs one collection per distinct file rather than
    one per stamped AC. A sweep is what let a stamp read green for two days against a test that
    did not exist; a per-AC subprocess is what made checking for that unaffordable.

    Returns None - not False - for a verifier whose selector cannot be resolved this way
    (`manual`, `grep`, `shell`, a runner that is absent, a file that will not collect).
    Unanswerable is not the same fact as unresolvable, and reporting it as stale would mark
    every non-pytest stamp dead.
    """
    head = (expr.split(None, 1)[0].lower() if expr.split() else "")
    if head not in _COLLECTABLE or _is_manual(expr):
        return None
    if not shutil.which(head):
        return None  # the runner is absent here; that says nothing about the selector
    try:
        kind, argv = _build_command(expr, cwd=cwd)
    except ValueError:
        return None
    if not isinstance(argv, list) or len(argv) < 2:
        return None
    # argv is `pytest -q <target> [-k pat]`. The file target is read by the ONE target parser.
    target, test_file = _selector_target(expr, cwd)
    if target is None:
        return None
    nodes = _collect_nodes(test_file, cwd)
    if nodes is None:
        return False  # the file itself does not collect - the node/pattern cannot resolve
    # Node address: the exact id (or a prefix of it, for a class selecting its methods).
    if "::" in target:
        return any(n == target or n.startswith(target + "::") for n in nodes)
    # -k pattern: pytest's -k is a boolean expression over substring matches of the node id.
    kflag = argv.index("-k") if "-k" in argv else -1
    if kflag != -1 and kflag + 1 < len(argv):
        pat = argv[kflag + 1]
        return _k_selects(pat, nodes)
    # A bare file target with no filter selects whatever it collects.
    return bool(nodes)


#: One token of a pytest `-k` expression: a parenthesis, an operator, or a substring operand.
_K_TOKEN_RE = re.compile(r"\(|\)|\band\b|\bor\b|\bnot\b|[^\s()]+")


def _k_selects(pattern: str, nodes: list[str]) -> bool:
    """Does pytest's `-k <pattern>` match any node id? Supports the `and/or/not` and
    parenthesised forms pytest accepts, over case-insensitive substring matches - enough to
    answer "does this select anything" without importing pytest's own expression engine."""
    tokens = _K_TOKEN_RE.findall(pattern)
    for node in nodes:
        low = node.lower()
        reduced = [
            tok if tok in ("and", "or", "not", "(", ")")
            else ("True" if tok.lower() in low else "False") for tok in tokens]
        try:
            if _eval_bool(reduced):
                return True
        except SyntaxError:
            return True  # an expression we cannot evaluate: assume it selects, never false-dead
    return False


def _k_or_terms(pattern: str) -> list[str]:
    """The top-level `or` operands of a `-k` expression, each re-joined from its tokens. `or`
    binds loosest, so every operand is a complete expression of its own; one inside parentheses
    belongs to its group and is not split."""
    terms: list[list[str]] = [[]]
    depth = 0
    for tok in _K_TOKEN_RE.findall(pattern):
        depth += (tok == "(") - (tok == ")")
        if tok == "or" and depth == 0:
            terms.append([])
        else:
            terms[-1].append(tok)
    return [" ".join(t) for t in terms]


def _k_term_files(argv: list[str]) -> tuple[list[str], list[str]]:
    """`(or-joined -k terms, test files)` that `dead_k_terms` judges for a built pytest argv, or
    `([], [])` where it judges none: no `-k` with a value, fewer than two top-level `or` terms, no
    `.py` file beside the `-k`, or a node address there."""
    if "-k" not in argv[:-1]:
        return [], []
    k = argv.index("-k")
    terms = _k_or_terms(argv[k + 1])
    rest = argv[1:k] + argv[k + 2:]
    files = [a for a in rest if a.endswith(".py") and a[0] not in "-@"]
    if len(terms) < 2 or not files or any("::" in a for a in rest):
        return [], []
    return terms, files


def dead_k_terms(expr: str, cwd=None) -> list[str]:
    """The `or`-joined `-k` terms of a pytest selector that select nothing while another term
    selects something. Empty when every term is live, when there is no top-level `or`, when
    the selector cannot be answered here, and when EVERY term is dead: that selector selects
    nothing, which `selector_resolves` already reports.

    Resolving the expression whole let a live term hide a dead one, so a stamp read green while
    the part of the claim the dead term stood for verified nothing. Every file the selector
    names is collected, because pytest's `-k` spans them all."""
    head = expr.split(None, 1)[0].lower() if expr.split() else ""
    if head not in _COLLECTABLE or _is_manual(expr) or not shutil.which(head):
        return []
    try:
        _kind, argv = _build_command(expr, cwd=cwd)
    except Exception:  # noqa: BLE001 - a selector that will not build has no terms to judge
        return []
    if not isinstance(argv, list):
        return []
    terms, files = _k_term_files(argv)
    if not files:
        return []
    nodes: list[str] = []
    for test_file in files:
        got = _collect_nodes(test_file, cwd)
        if got is None:
            return []  # a file that will not collect is judged by `selector_resolves`
        nodes += got
    dead = [t for t in terms if not _k_selects(t, nodes)]
    return dead if len(dead) < len(terms) else []


def _eval_bool(tokens: list[str]) -> bool:
    """Evaluate a token stream of `True`/`False`/`and`/`or`/`not`/parens, with Python's
    precedence: `not` binds tightest, then `and`, then `or`.

    This replaced `eval()`, which bandit flags as B307 and which carried a `# noqa: S307` that
    silences ruff and NOT bandit - so the lane failed while the code looked annotated. The
    operands were only ever ours, so the risk was theoretical; the reason to remove it anyway is
    that a suppression has to be re-argued by every reader, and a parser that cannot execute
    anything does not. Checked against Python's own evaluation over 5,000 generated expressions.

    Raises `SyntaxError` on a malformed stream. The caller reads that as "assume it selects",
    because a `-k` expression this cannot parse must never be reported as selecting nothing.
    """
    pos = 0

    def peek() -> str | None:
        return tokens[pos] if pos < len(tokens) else None

    def take() -> str:
        nonlocal pos
        tok = tokens[pos]
        pos += 1
        return tok

    def atom() -> bool:
        tok = peek()
        if tok == "(":
            take()
            value = or_expr()
            if peek() != ")":
                raise SyntaxError(outside_text.own("unbalanced parenthesis"))
            take()
            return value
        if tok == "not":
            take()
            return not atom()
        if tok in ("True", "False"):
            return take() == "True"
        raise SyntaxError(outside_text.own("unexpected token {tok}", tok=repr(tok)))

    def and_expr() -> bool:
        value = atom()
        while peek() == "and":
            take()
            value = atom() and value
        return value

    def or_expr() -> bool:
        value = and_expr()
        while peek() == "or":
            take()
            value = and_expr() or value
        return value

    result = or_expr()
    if pos != len(tokens):
        raise SyntaxError(outside_text.own("trailing tokens"))
    return result


def selector_near_miss(expr: str, cwd=None) -> str | None:
    """For a selector that does NOT resolve, the closest node that DOES - or None.

    A refusal saying only "this does not resolve" sends the author back to grep, which is the
    step they skipped to get here. The overwhelmingly common cause is a real test named slightly
    wrong - this repository's own scar is a class name typed as it OUGHT to have been rather than
    read off the file, twice in one session - so naming the near miss closes the loop where it
    actually broke.

    Reuses `_build_command` and the `_collect_nodes` cache rather than parsing selectors a second
    time: the divergent-reader defect is the one CR0508 exists to avoid, and a hint that disagreed
    with the refusal about what a selector means would be worse than no hint.

    Best-effort by construction. None whenever there is nothing confident to say, so a caller can
    always render it as an optional clause.
    """
    target, test_file = _selector_target(expr, cwd)
    if target is None or "::" not in target:
        return None
    node = target.partition("::")[2]
    nodes = _collect_nodes(test_file, cwd)
    if not nodes:
        return None
    parts = [p for p in node.split("::") if p]
    if not parts:
        return None
    # The recurring shape: right file, right METHOD, wrong class. Answer it exactly - a node
    # whose final segment matches names the class the author meant.
    leaf = parts[-1]
    same_leaf = [n for n in nodes if n.rsplit("::", 1)[-1] == leaf and n != target]
    if same_leaf:
        return f"did you mean {same_leaf[0]}"
    # A node hanging BELOW a collected test (`file::Class::test_x::extra`) names nothing pytest
    # can select; the test it hangs off is what was meant.
    below = "::".join([test_file, *parts[:-1]])
    if len(parts) > 1 and below in nodes:
        return f"did you mean {below}"
    # Otherwise the closest name among the segments collected UNDER THE SAME PREFIX - the
    # methods of the named class, or the module-level names for a module-level selector.
    # This branch used to gather candidates from every class at that depth, which made a
    # NEW method on an existing class a "near miss" of any method anywhere in the file that
    # happened to resemble it - measured over one 360-node module, all three of a sibling unit's
    # own selectors would have been refused. A class the file does not collect has no prefix here and
    # therefore no candidates, which is what lets a not-yet-written class file (see
    # `file_finding._classify_selector`).
    import difflib  # noqa: PLC0415 - local: only reached on a refusal path
    depth = len(parts) - 1
    prefix = parts[:-1]
    candidates = {seg[depth] for seg in (n.split("::")[1:] for n in nodes)
                  if len(seg) > depth and seg[:depth] == prefix}
    close = difflib.get_close_matches(parts[-1], sorted(candidates), n=1, cutoff=0.6)
    if close:
        where = "::".join([test_file, *prefix]) if prefix else test_file
        return f"no `{parts[-1]}` in {where}; did you mean `{close[0]}`"
    return None


#: The node a pytest FAIL names as not found: pytest's own line, or the `--batch` cache's.
_NOT_FOUND_RE = re.compile(r"(?:ERROR: not found: |no such test node: )(\S+?::\S+)")


def _not_found_hints(fail: dict, repo_root: Path) -> list[str]:
    """The near-miss hint for each node a pytest FAIL reports as not found, in order.

    Read from pytest's own `not found` lines, never from the selector: a multi-node selector's
    first argument may be a node that exists, and the near-miss reader answers a real node with
    itself. Only a pytest FAIL is read - the recorded-not-verified FAIL's text is the author's
    own reason, which may say "not found" about anything. Best-effort: [] when nothing is
    confident, and a hint never displaces the FAIL."""
    if fail.get("kind") != "pytest":
        return []
    hints: list[str] = []
    root = Path(repo_root).resolve()
    for target in _NOT_FOUND_RE.findall(fail.get("stderr") or ""):
        path, _, node = target.partition("::")
        p = Path(path)
        if p.is_absolute():
            try:
                path = p.resolve().relative_to(root).as_posix()
            except ValueError:
                continue
        try:
            hint = selector_near_miss(f"pytest {path}::{node}", cwd=repo_root)
        except Exception:  # noqa: BLE001 - a hint must never displace the FAIL
            hint = None
        if hint and hint not in hints:
            hints.append(hint)
    return hints


def _uncollectable_because_absent(test_file: str, cwd=None) -> str:
    """The path this tree does not hold that stops `test_file` collecting, or `""`.

    Distinguishes an INCOMPLETE TREE from a BROKEN TEST, which have opposite remedies. pytest
    reports the first missing thing it hits; when that thing is itself absent from the tree the
    file is unevaluable here, and when the file is simply broken there is nothing absent to name
    and it stays a dead stamp.
    """
    try:
        cp = subprocess.run(["pytest", "--collect-only", "-q", test_file],
                            capture_output=True, text=True, timeout=120,
                            cwd=str(cwd) if cwd else None)
    except (OSError, subprocess.SubprocessError):
        return ""
    blob = (cp.stdout or "") + (cp.stderr or "")
    for m in re.finditer(r"(?:FileNotFoundError|No such file or directory)[^\n]*?"
                         r"['\"]([^'\"\n]+\.py)['\"]", blob):
        named = m.group(1)
        probe = Path(named)
        if not probe.is_absolute():
            probe = (Path(cwd) / named) if cwd else probe
        if not probe.exists():
            return named
    return ""


def unevaluable_stamps(path: Path, cwd=None) -> list[dict]:
    """Stamped-green ACs in `path` whose verifier names a file THIS TREE DOES NOT HOLD.

    The companion to `unresolvable_stamps`, and a SUBSET of it: `selector_resolves` reports both
    as unresolvable, deliberately, because its contract serves the write guard and revert-check
    too - where a selector naming a file that is not there IS a defect. Conformance is the one
    caller that must tell them apart, so the distinction is drawn HERE and subtracted there,
    rather than by widening a predicate three lanes depend on.

    A stamp is dead when the thing it points at is broken, and unevaluable when this tree simply
    does not hold it. Counting the second as the first made the conformance figure a function of
    tree completeness rather than of the corpus, which is BG0628.
    """
    out: list[dict] = []
    text = sdlc_md.read_text_safe(path)
    for block in criteria_blocks(text):
        if (block.verified_state or "").strip().lower() != "yes" or not block.verifier:
            continue
        head = (block.verifier.split(None, 1)[0].lower() if block.verifier.split() else "")
        if head not in _COLLECTABLE or _is_manual(block.verifier):
            continue
        _target, test_file = _selector_target(block.verifier, cwd)
        if not test_file or refusal(text, block.verifier, cwd, path):
            continue
        here = (Path(cwd) / test_file if cwd else Path(test_file))
        if not here.exists():
            out.append({"ac": block.ac_id, "verifier": block.verifier, "missing": test_file,
                        "record": sdlc_md.extract_record_id(path.stem) or path.stem})
            continue
        # PRESENT BUT UNCOLLECTABLE BECAUSE THE TREE IS INCOMPLETE. Checking only the selector's
        # own file was too narrow: a test file can be here while the modules it imports are not,
        # and a review measured the consequence - a checkout without `.claude/skills/sdlc-studio/`
        # read 727/814 with 5 non-conformant against 731/814 with 1, because
        # `tools/tests/test_lint_corpus.py` is present and dies on
        # `FileNotFoundError: .../scripts/tests/gitutil.py`. That is the same "this tree cannot
        # answer" fact as an absent file, so it belongs in the same bucket.
        #
        # A file that fails to collect for its OWN reasons - a syntax error, a genuinely missing
        # import - is NOT this: that is real debt and must stay a dead stamp. The two are told
        # apart by whether the import it cannot find is itself absent from the tree.
        if _collect_nodes(test_file, cwd) is None:
            why = _uncollectable_because_absent(test_file, cwd)
            if why:
                out.append({"ac": block.ac_id, "verifier": block.verifier, "missing": why,
                            "record": sdlc_md.extract_record_id(path.stem) or path.stem})
    return out


def unresolvable_stamps(path: Path, cwd=None) -> list[dict]:
    """Stamped-green ACs in `path` whose verifier no longer selects anything.

    Only ACs recorded as verified are examined: an unstamped AC makes no claim, so a dead
    selector there is the author's business at the next run, not a false green on disk.
    """
    out: list[dict] = []
    text = sdlc_md.read_text_safe(path)
    for block in criteria_blocks(text):
        if (block.verified_state or "").strip().lower() != "yes" or not block.verifier:
            continue
        if (not refusal(text, block.verifier, cwd, path)
                and selector_resolves(block.verifier, cwd) is False):
            out.append({"ac": block.ac_id, "verifier": block.verifier,
                        "record": sdlc_md.extract_record_id(path.stem) or path.stem})
    return out


def dead_k_term_stamps(path: Path, cwd=None) -> list[dict]:
    """Stamped-green ACs in `path` whose `-k` carries a term `dead_k_terms` finds dead."""
    out: list[dict] = []
    text = sdlc_md.read_text_safe(path)
    for block in criteria_blocks(text):
        if ((block.verified_state or "").strip().lower() != "yes" or not block.verifier
                or refusal(text, block.verifier, cwd, path)):
            continue
        terms = dead_k_terms(block.verifier, cwd)
        if terms:
            out.append({"ac": block.ac_id, "verifier": block.verifier, "terms": terms,
                        "record": sdlc_md.extract_record_id(path.stem) or path.stem})
    return out


#: A script is CLI-BEARING when it exposes an entry point a user runs. Both markers, because
#: a module with `main()` and no parser is a library with a convenience runner, and one with a
#: parser and no `main()` is not reachable as a command either.
_CLI_MARKERS = ("def main(", "argparse")

#: What entering the front door LOOKS LIKE in a test's source. Deliberately about execution -
#: calling the entry point, or running the script as a process - never about naming. A
#: convention is satisfied by a rename; this must not be.
_LANE_MARKERS = ("main(", "subprocess.run", "subprocess.check", "runpy", "check_output")

# Helpers a scoped node calls, for the one-level resolution in `_enters_the_lane`. `self.x(` and
# a bare `x(` both, because these suites use module-level helpers as often as methods.
_HELPER_CALL_RE = re.compile(r"(?:self\.)?\b(_[A-Za-z0-9_]+)\s*\(")


def _lane_test_paths(expr: str) -> list[str]:
    """The test FILES a runner expression names.

    Separate from `_verifier_targets`, which reads the `grep`/`file` DSL operands and returns
    nothing for a runner selector. A pytest node id carries the path before `::`; jest, vitest
    and go all name the file plainly. Extensions rather than a runner table, so a runner added
    tomorrow is covered instead of silently exempt (LL0013).
    """
    out = []
    for token in expr.replace("'", " ").replace('"', " ").split():
        path = token.split("::", 1)[0]
        if path.endswith((".py", ".js", ".ts", ".tsx", ".go")) and "/" in path:
            out.append(path)
    return out


def _is_cli_bearing(path: Path) -> bool:
    text = sdlc_md.read_text_safe(path)
    return bool(text) and all(m in text for m in _CLI_MARKERS)


def _node_source(text: str, node: str) -> str | None:
    """The source of ONE test function, by name, or None when it cannot be isolated.

    Whole-file matching is what made the first version of this detector useless: these test
    modules are thousands of lines, so a single `main([...])` call anywhere marked every
    criterion in the file clean. Measured over 615 units it reported ZERO findings - a
    detector that never fires. The verifier names a node; judge that node.
    """
    if not node:
        return None
    lines = text.splitlines()
    start = None
    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith(("def ", "async def ")) and f" {node}(" in f" {stripped[4:]}":
            start = i
            break
        if stripped.startswith(f"def {node}(") or stripped.startswith(f"async def {node}("):
            start = i
            break
    if start is None:
        return None
    indent = len(lines[start]) - len(lines[start].lstrip())
    body = [lines[start]]
    for line in lines[start + 1:]:
        if line.strip() and (len(line) - len(line.lstrip())) <= indent:
            break
        body.append(line)
    return "\n".join(body)


def _enters_the_lane(test_path: Path, node: str = "") -> bool:
    """Whether the verifier's own test SOURCE shows it entering the shipped entry point.

    Scoped to the named node where the selector gives one. Falls back to the whole file only
    when the node cannot be isolated - and that fallback is deliberately permissive, because
    reporting a criterion whose test could not even be located would be noise about the
    detector rather than about the code.
    """
    text = sdlc_md.read_text_safe(test_path)
    if not text:
        return False
    scoped = _node_source(text, node) if node else None
    if scoped is None:
        return any(m in text for m in _LANE_MARKERS)
    if any(m in scoped for m in _LANE_MARKERS):
        return True
    # ONE level of same-file helper. A class that shells the CLI once in a `_run` helper and
    # calls `self._run(...)` from every method is a correct and common shape, and scoping to the
    # node alone reports it as never entering the lane - which is a detector telling tested work
    # it is untested. One level only: resolving a call graph would restore the whole-file
    # permissiveness that made the first version report 0/615.
    for name in set(_HELPER_CALL_RE.findall(scoped)):
        helper = _node_source(text, name)
        if helper and any(m in helper for m in _LANE_MARKERS):
            return True
    return False


def lane_check(root, unit_paths) -> list[dict]:
    """Criteria whose verifiers never enter the shipped entry point.

    US0577 shipped `brief_fingerprint` with a passing acceptance test and a feature that did
    not work: the test computed it IN-PROCESS while the CLI never called it. A library test
    cannot see a missing lane, because the wiring between entry point and function is exactly
    the part it does not exercise - and that is where this defect class lives.

    Reported, never failed. The yield is measured before the check is allowed to block, on the
    same terms the claim-drift lane shipped under.
    """
    root = Path(root)
    out: list[dict] = []
    for path in unit_paths:
        path = Path(path)
        text = sdlc_md.read_text_safe(path)
        if not text:
            continue
        declared = [f.strip().strip("`") for f in sdlc_md.affects_files(text)]
        cli = [d for d in declared
               if d.endswith(".py") and _is_cli_bearing(root / d)]
        if not cli:
            continue  # nothing here is reachable as a command; the question does not arise
        # PER UNIT, not per criterion. Judged per AC this flagged 563 of 615 units, because
        # most individual tests legitimately exercise a library function and not every
        # criterion is about the command. The defect being caught is narrower and precise:
        # a unit that ships a CLI change where NOTHING in its own verifiers ever enters the
        # entry point. That is exactly US0577 - `brief_fingerprint` had a passing acceptance
        # test computing it in-process while no command called it at all.
        checked, entered, first = [], False, None
        for block in criteria_blocks(text):
            expr = (block.verifier or "").strip()
            if not expr or expr.lower().startswith("manual"):
                continue
            node = ""
            for token in expr.split():
                if "::" in token:
                    node = token.rsplit("::", 1)[-1]
                    break
            targets = [root / tgt for tgt in _lane_test_paths(expr)]
            targets = [t for t in targets if t.exists()]
            if not targets:
                continue
            checked.append(expr)
            first = first or (block.title or expr[:60])
            if any(_enters_the_lane(t, node) for t in targets):
                entered = True
                break
        if checked and not entered:
            out.append({
                "unit": sdlc_md.extract_record_id(path.stem) or path.stem,
                "ac": first or "",
                "cli": cli,
                "verifier": checked[0],
                "why": f"this unit changes a command ({', '.join(cli)}) and NONE of its "
                       f"{len(checked)} verifier(s) enters the shipped entry point - the "
                       f"wiring is the part a library test does not exercise",
            })
    return out


def duplicate_verifiers(paths) -> list[dict]:
    """Verify commands shared by more than one criterion of ONE artefact.

    Two criteria of one unit sharing a selector cannot both be discriminating: a regression in
    either behaviour fails both, and neither tells you which one broke. It is also how a
    whole-file selector spreads - `discover -p test_x.py` copied onto every AC of a story
    reads as green evidence for criteria it never separately exercised.

    Judged within one artefact only. A bug naming its fixing story's selector is correct
    sharing - the bug's fix IS the story's criteria - so two artefacts naming one run are never
    a group. Reported per shared command with every AC that claims it, as advice: `lint` prints
    it and the review brief notes it, and neither refuses anything.
    """
    seen: dict[tuple[str, str], list[str]] = {}
    written: dict[tuple[str, str], set[str]] = {}
    for p in paths:
        if not p.exists():
            continue
        text = sdlc_md.read_text_safe(p)  # a corrupt story must not abort the duplicate scan
        rec = sdlc_md.extract_record_id(p.stem) or p.stem
        for block in criteria_blocks(text):
            if not block.verifier or refusal(text, block.verifier, path=p):
                continue
            expr = dup_group_key(block.verifier)
            if _is_manual(expr):
                continue
            # Grouped on the RESOLVED command, so two criteria that name one run in different
            # words join the group they actually share instead of forming a group of one under
            # each spelling and being reported as no duplicate at all.
            seen.setdefault((rec, expr), []).append(f"{rec} {block.ac_id}")
            written.setdefault((rec, expr), set()).add(" ".join(block.verifier.split()))
    out = []
    for key, acs in sorted(seen.items()):
        if len(acs) < 2:
            continue
        # REPORTED as the author wrote it, never as the internal key. The key is a resolved argv
        # - `-q` the runner supplies, flags in sorted order - and quoting that back at an author
        # names a line that appears nowhere in their file. The lowest spelling is taken so the
        # identity is deterministic, and every other spelling in the group is listed beside it,
        # since "these two lines are the same run" is the whole finding when they differ.
        spellings = sorted(written.get(key) or [key[1]])
        row = {"verifier": spellings[0], "acs": acs}
        if len(spellings) > 1:
            row["also_written"] = spellings[1:]
        out.append(row)
    return out


# The runners a Verify verb shells out to, for the advisory availability check.
# `shell` and `manual` are exempt (sh is always present / nothing runs).
_RUNNER_BINARIES = {"pytest": ("pytest",), "jest": ("jest",), "vitest": ("vitest",),
                    "go": ("go",), "rg": ("rg",), "http": ("curl", "jq")}


def lint_runner_available(expr: str, _which=None) -> str | None:
    """Advisory: the Verify expression's runner is absent from THIS machine's PATH.

    Strictly informational - the author machine's PATH may legitimately differ
    from the machine that verifies (CI, a teammate), so the wording owns that
    ambiguity and the check never blocks or fails anything on its own."""
    import shutil as _shutil
    which = _which or _shutil.which
    head = (expr.split(None, 1)[0].lower() if expr.split() else "")
    missing = [b for b in _RUNNER_BINARIES.get(head, ()) if which(b) is None]
    if not missing:
        return None
    names = ", ".join(missing)
    return (f"runner '{names}' is not on this machine's PATH - install it here, "
            f"rewrite the line, or ignore if verification runs elsewhere (advisory)")


def _expand_globs(paths: list[str], cwd) -> list[str]:
    """Expand any glob path against cwd - the grep verb runs argv, with no shell to expand it.

    An unmatched glob passes through literally so the tool reports an honest not-found (a real
    failing AC) rather than silently matching nothing. A plain path is returned untouched.
    """
    out: list[str] = []
    for p in paths:
        if any(ch in p for ch in "*?["):
            base = os.path.join(str(cwd), p) if cwd else p
            hits = sorted(glob.glob(base, recursive=True))
            out.extend(hits if hits else [p])
        else:
            out.append(p)
    return out


#: The Node test runners a Verify verb reaches, each taking its test name through `-t`.
_NODE_RUNNERS = ("jest", "vitest")
_NAME_FLAGS = ("-t", "--testNamePattern")
_JS_REGEX_SPECIAL = re.compile(r"[\\^$.*+?()[\]{}|]")


def _js_regex_literal(name: str) -> str:
    """`name` as a JavaScript regex that matches exactly that text: each metacharacter
    backslash-escaped, which JavaScript's RegExp, with or without its `u` flag, and Python's
    `re` both read as the character itself."""
    return _JS_REGEX_SPECIAL.sub(lambda m: "\\" + m.group(0), name)


def _node_runner_args(verb: str, tail: str) -> tuple[list[str], str] | None:
    """`(other arguments, name)` for a jest or vitest tail that names its test with `-t` or
    `--testNamePattern`, or None for the bare form, a tail that is only a name pattern.

    The other arguments keep their order, so a test file stays the positional argument the
    runner expects. The name a `-t` carries is a literal test name. A tail shlex cannot split
    is the bare form, because a bare pattern never needed quoting to be read.
    """
    try:
        args = shlex.split(tail)
    except ValueError:
        return None
    if not any(a in _NAME_FLAGS or a.startswith("--testNamePattern=") for a in args):
        return None
    rest: list[str] = []
    names: list[str] = []
    i = 0
    while i < len(args):
        a = args[i]
        if a in _NAME_FLAGS:
            if i + 1 >= len(args):
                raise ValueError(outside_text.own("{verb_}: {a} needs a test name after it", verb_=verb, a=a))
            names.append(args[i + 1])
            i += 2
            continue
        if a.startswith("--testNamePattern="):
            names.append(a.split("=", 1)[1])
        else:
            rest.append(a)
        i += 1
    if len(names) > 1:
        raise ValueError(outside_text.own(
                "{verb_}: name the test once; the line gives {count} names",
                verb_=verb,
                count=len(names)))
    if not names[0]:
        raise ValueError(outside_text.own("{verb_}: the test name after -t is empty", verb_=verb))
    return rest, names[0]


def _node_runner_argv(argv: list[str], cwd) -> list[str]:
    """How a jest or vitest command is launched: the bare binary when it is on PATH, else the
    project's own `node_modules/.bin` copy, else `npx --no-install`, which finds a copy further
    up a workspace and never downloads one mid-verify. With none of them the bare binary runs,
    and its absence is reported as the missing runner it is."""
    binary = argv[0]
    if shutil.which(binary):
        return argv
    local = os.path.join(os.path.abspath(str(cwd or ".")), "node_modules", ".bin", binary)
    if os.path.isfile(local) and os.access(local, os.X_OK):
        return [local, *argv[1:]]
    if shutil.which("npx"):
        return ["npx", "--no-install", *argv]
    return argv


def _build_command(expr: str, allow_fallback: bool = False, cwd=None, *,
                   globs: bool = True) -> tuple[str, list[str] | str]:
    """Translate a verifier expression into a subprocess command.

    Returns (kind, command) where command is a list for argv-style runs or
    a string for shell=True runs. An unrecognised head raises ValueError unless
    `allow_fallback` is set - so a typo or stray prose line is an invalid verifier,
    not a silent shell execution. The legacy whole-expression-as-shell
    behaviour stays available behind the opt-in. `globs=False` leaves a `grep` line's glob as it
    is written, for a caller that only reads the line: expanding one walks the folders it names.
    """
    # Split first token
    parts = expr.split(None, 1)
    head = parts[0].lower() if parts else ""
    tail = parts[1] if len(parts) > 1 else ""

    if head == "pytest" and tail:
        # The verdict reads pytest's summary line, which it prints only at verbosity -1 or above,
        # so a `-q` on the line would stack on ours and hide every skip. A trailing
        # `--verbosity=-1` sets the level whatever the line asks for; the leading `-q` stays so
        # the run-identity key still folds a `-q` the line repeats. A `--` ends pytest's options.
        args = shlex.split(tail)
        cut = args.index("--") if "--" in args else len(args)
        return "pytest", ["pytest", "-q", "-rfEs", *args[:cut], "--verbosity=-1", *args[cut:]]
    if head in _NODE_RUNNERS and tail:
        base = ["vitest", "run"] if head == "vitest" else ["jest"]
        named = _node_runner_args(head, tail)
        if named is None:
            # The bare form: the whole tail is the name pattern, a regex, as it always was.
            return head, [*base, "-t", tail.strip('"\'')]
        rest, name = named
        # The name goes in front of a `--`, after which the runner reads no option at all.
        cut = rest.index("--") if "--" in rest else len(rest)
        return head, [*base, *rest[:cut], "-t", _js_regex_literal(name), *rest[cut:]]
    if head == "go" and tail:
        # Format: go <path> -run <node>
        return "go", ["go", "test"] + shlex.split(tail)
    if head == "file" and tail:
        path = tail.strip('"\'')
        return "file", ["test", "-e", path]
    if head == "grep" and tail:
        # grep <regex> <path>  - the path may be a glob (e.g. src/**/*.ts).
        try:
            args = shlex.split(tail)
        except ValueError as e:
            raise ValueError(outside_text.own("grep: {e}", e=e))
        patterns, paths, ignore_case = _grep_operands(args)
        # The verb runs as an argv list (no shell), so a glob would otherwise reach rg/grep
        # literally and always miss - the documented `src/**/*.ts` example matched present code
        # only after this expansion, against cwd, before the tool sees the paths.
        paths = _expand_globs(paths, cwd) if globs else paths
        # rg (Rust regex) when present, else grep -rqE (POSIX ERE). Different dialects: keep grep
        # patterns POSIX-ERE-portable, or install rg for consistent behaviour - see
        # reference-verify.md.
        #
        # `-e <pattern>` and a `--` terminator, never a bare positional: a pattern that starts
        # with a dash (`-Ran`, `--foo`) was otherwise read by the tool as its own flags, so the
        # AC silently stopped searching for what it said it searched for - it errored out, or
        # worse, ran a different search and reported on that.
        pat_args = [a for p in patterns for a in ("-e", p)]
        case = ["-i"] if ignore_case else []
        if shutil.which("rg"):
            return "grep", ["rg", "-q", *case, *pat_args, "--"] + paths
        return "grep", ["grep", "-rqE", *case, *pat_args, "--"] + paths
    if head == "http" and tail:
        return "http", _build_http(tail)
    if head == "shell" and tail:
        return "shell", tail  # shell=True

    if allow_fallback:
        # Legacy opt-in: treat the whole expression as a shell command.
        return "shell", expr
    raise ValueError(
        outside_text.own(
                "unrecognised verifier {head} - use a DSL verb "
                "(pytest/jest/vitest/go/file/grep/http/eval) or prefix an explicit `shell` to "
                "run it as a shell command",
                head=repr(head)))


_HTTP_SCHEMES = ("http", "https")


def _restricted_http_hosts() -> tuple[str, ...]:
    """Host allow-list for the `http` verb. Non-empty turns on restricted mode: a target
    host outside the list is refused. Sourced from SDLC_VERIFY_HTTP_HOSTS (comma-separated);
    empty by default (unrestricted, subject only to the scheme floor)."""
    raw = os.environ.get("SDLC_VERIFY_HTTP_HOSTS", "")
    return tuple(h.strip().lower() for h in raw.split(",") if h.strip())


def _check_http_target(url: str) -> None:
    """Safety floor for the `http` verb, enforced before a curl command is built:
    only http/https schemes (blocks file://, ftp://, gopher:// SSRF vectors), and - when a
    host allow-list is configured (restricted mode) - only allow-listed hosts. Raises
    ValueError (an invalid verifier, exit 2) when the target is refused."""
    parsed = urlparse(url)
    scheme = parsed.scheme.lower()
    if scheme not in _HTTP_SCHEMES:
        # refuse an empty scheme in every mode: a scheme-less URL lets curl guess the protocol
        # from the host (an `ftp.`-prefixed host goes FTP), defeating the http/https-only floor.
        raise ValueError(outside_text.own(
                "http: scheme {value} is not permitted (only http/https)",
                value=repr(scheme or '(none)')))
    allowed = _restricted_http_hosts()
    if allowed:
        # (an empty scheme is already refused above, in every mode)
        host = (parsed.hostname or "").lower()
        if host not in allowed:
            raise ValueError(
                outside_text.own(
                        "http: host {host} is not in the allow-list {value} (restricted mode)",
                        host=repr(host),
                        value=list(allowed)))


def _build_http(tail: str) -> str:
    """Translate `http GET /url -- .field == "x"` into a curl+jq shell pipe."""
    # Split on " -- " to separate URL from jq assertion
    if " -- " not in tail:
        raise ValueError(outside_text.own("http: expected `METHOD URL -- <jq assertion>`"))
    url_part, jq_expr = tail.split(" -- ", 1)
    url_parts = url_part.split(None, 1)
    if len(url_parts) != 2:
        raise ValueError(outside_text.own("http: expected `METHOD URL`"))
    method, url = url_parts
    method = method.upper()
    _check_http_target(url)
    # Escape single quotes in the jq expression
    jq_expr_escaped = jq_expr.replace("'", "'\\''")
    curl = f"curl -sf -X {shlex.quote(method)} {shlex.quote(url)}"
    return f"{curl} | jq -e '{jq_expr_escaped}' > /dev/null"


# -----------------------------------------------------------------------------
# Story update
# -----------------------------------------------------------------------------


def _lines_as_written(text: str) -> list[str]:
    """`text.splitlines()`, each line that ends in a break only Unicode calls one (U+2028, a form
    feed) keeping it, so that `_joined` writes it back and no text after it becomes a line."""
    return [ln.rstrip("\r\n") for ln in text.splitlines(keepends=True)]


def _runs_on(line: str) -> bool:
    return line.splitlines() != [line] and bool(line)


def _joined(lines: list[str]) -> str:
    return "".join(ln if _runs_on(ln) else ln + "\n" for ln in lines)


def update_verified(lines: list[str], block: ACBlock, new_state: str) -> list[str]:
    """Return a modified list of lines with the AC's Verified state set.

    Adds a new Verified line if one does not exist. Preserves original
    indentation.
    """
    today = sdlc_md.now_date()
    new_line = None

    if not lines:
        return lines

    if block.verified_line is not None and block.verified_line < len(lines):
        orig = lines[block.verified_line]
        indent_match = re.match(r"^(\s*)", orig)
        indent = indent_match.group(1) if indent_match else ""
        new_line = (f"{indent}- **Verified:** {new_state}" if "(" in new_state
                    else f"{indent}- **Verified:** {new_state} ({today})")
        lines = lines.copy()
        lines[block.verified_line] = new_line + (orig[-1] if _runs_on(orig) else "")
        return lines

    # Insert after the Verify line or last bullet. Clamp to the file bounds so
    # malformed markdown (a stale line index past EOF) can never IndexError.
    insert_at = block.insert_after if block.insert_after is not None else block.heading_line
    insert_at = max(0, min(insert_at, len(lines) - 1))
    # Inherit indent from the line we're inserting after
    base = lines[insert_at]
    indent_match = re.match(r"^(\s*)", base)
    indent = indent_match.group(1) if indent_match else ""
    new_line = f"{indent}- **Verified:** {new_state} ({today})"
    while insert_at < len(lines) - 1 and _runs_on(lines[insert_at]):
        insert_at += 1      # the rest of that line: a stamp in the middle of one is not read
    # a page that ends on such a break has its last line ended first, for the same reason
    ended = [""] if _runs_on(lines[insert_at]) else []
    lines = lines[: insert_at + 1] + ended + [new_line] + lines[insert_at + 1 :]
    return lines


# -----------------------------------------------------------------------------
# Orchestration
# -----------------------------------------------------------------------------


@dataclass
class StoryReport:
    path: str
    ac_count: int = 0
    verified: int = 0
    failed: int = 0
    stale: int = 0
    manual: int = 0        # AC authored `Verify: manual ...` - a declared human-checked judgement
    vacuous: int = 0       # AC whose verifier exited 0 having run no tests - counted as failed
    partly_skipped: int = 0  # AC whose pytest target ran only in part - counted as failed too
    unspecified: int = 0   # AC with NO Verify: line at all - an omission, not a declaration
    passed: list[str] = field(default_factory=list)
    failures: list[dict] = field(default_factory=list)
    changed: int = 0
    flips: list[dict] = field(default_factory=list)  # pending/applied (ac, old_state, new_state)
    # Reasons an author wrote after a `Verified:` value. Group 4 of the widened pattern is
    # the whole point of widening it, and before BG0733 nothing consumed it for a POSITIVE
    # verdict - `manual - confirmed independently by the reviewer` reached no reader at all.
    recorded_reasons: list[dict] = field(default_factory=list)
    # sha256 over the ACs and their verifiers as they stood at verification time; the
    # Done gate compares it to the story's current fingerprint (see `ac_fingerprint`)
    ac_fingerprint: str = ""
    #: For a unit on the small-change path, the content of its declared files when the run began
    #: (`small_change.code_state`), so its terminal transition can tell that code has moved on.
    code: dict[str, list[str]] | None = None
    #: Per criterion, a hash of the Verify expression(s) it was last verified under. Written to
    #: the report so the next run can tell a pass under a changed expression from a re-run.
    verifier_fingerprints: dict[str, str] = field(default_factory=dict)
    #: Criteria red in the batched pass and green when run alone: `{ac, verifier, load,
    #: threshold, over}`, the load being the one shared probe's reading when the retry went green.
    flaky: list[dict] = field(default_factory=list)
    #: Per criterion, `{line: milliseconds}` for each of its lines that ran and was judged, passing
    #: or red. A line with no time of its own, timed out, vacuous or skipped is not in it.
    run_ms: dict[str, dict[str, int]] = field(default_factory=dict)


class Turns:
    """Runs that may go beside one another, and runs that must be alone, for stories verified on a
    pool: a run alone waits for the others to end and holds back the next ones."""

    def __init__(self) -> None:
        self._turn = threading.Condition()
        self._running = 0       # the runs going beside one another
        self._waiting = 0       # the runs that want to be alone, one of which may be

    @contextlib.contextmanager
    def beside(self):
        with self._turn:
            self._turn.wait_for(lambda: not self._waiting)
            self._running += 1
        try:
            yield
        finally:
            with self._turn:
                self._running -= 1
                self._turn.notify_all()

    @contextlib.contextmanager
    def alone(self):
        with self._turn:
            self._waiting += 1
            self._turn.wait_for(lambda: not self._running)
            self._running = 1
        try:
            yield
        finally:
            with self._turn:
                self._running, self._waiting = 0, self._waiting - 1
                self._turn.notify_all()


#: The default factor a lone retry scales the per-verifier timeout by, and the config key that
#: sets it (`gate.solo_retry_timeout_factor`).
SOLO_RETRY_FACTOR_DEFAULT = 3


def solo_retry_factor(repo_root: Path) -> float:
    """The factor a lone retry multiplies the timeout by: `gate.solo_retry_timeout_factor`, a
    number above zero; anything else, or an unreadable config, reads as the default."""
    try:
        import config  # noqa: PLC0415 - sibling script, read only when a retry is launched
        raw = config.get(repo_root, "gate.solo_retry_timeout_factor", SOLO_RETRY_FACTOR_DEFAULT)
    except Exception:  # noqa: BLE001 - an unreadable config must not change a verdict
        return SOLO_RETRY_FACTOR_DEFAULT
    if isinstance(raw, bool) or not isinstance(raw, (int, float)) or raw <= 0:
        return SOLO_RETRY_FACTOR_DEFAULT
    return raw


def _load_reading(repo_root: Path) -> dict:
    """The host's load as `lib/drive.py load_probe` reads it, the one probe every caller shares;
    a probe that cannot run reads as no load."""
    try:
        from lib import drive  # noqa: PLC0415 - read only when a retry has gone green
        got = drive.load_probe(repo_root)
    except Exception:  # noqa: BLE001 - an unreadable probe must not change a verdict
        return {"load": None, "threshold": None, "over": False}
    return {"load": got.get("load"), "threshold": got.get("threshold"),
            "over": bool(got.get("over"))}


def verifier_fingerprint(block: ACBlock) -> str:
    """A short hash of every Verify expression in the block, in order."""
    import hashlib
    joined = chr(0x1d).join(v.strip() for v in block.verifiers)
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()[:16]


_EVIDENCE_RE = re.compile(r"^(\s*)-?\s*\*\*Evidence:\*\*", re.IGNORECASE)
_BLOCK_START_RE = re.compile(r"^\s*(#|- \[)")


def _indent_of(line: str) -> int:
    return len(line) - len(line.lstrip())


def drop_evidence(lines: list[str], block: ACBlock) -> list[str]:
    """Remove every `Evidence:` bullet of this criterion, wherever it sits among its bullets
    (before or after the Verified line), with its deeper-indented continuation, blank-line
    separated paragraphs included: it describes a run of an earlier expression. Sibling bullets
    at the same indent are kept."""
    if block.verified_line is None or block.verified_line >= len(lines):
        return lines
    floor = _indent_of(lines[block.verified_line])
    out = list(lines)
    start = block.heading_line + 1
    i = start
    while i < len(out):
        line = out[i]
        if _runs_on(out[i - 1]):                    # the rest of the line before: no bullet
            i += 1
            continue
        if line.strip() and (_indent_of(line) < floor or (i > start and _BLOCK_START_RE.match(line))):
            break
        m = _EVIDENCE_RE.match(line)
        if not m:
            i += 1
            continue
        indent = len(m.group(1))
        j = i + 1
        while j < len(out):
            if _runs_on(out[j - 1]):                # the rest of a line that goes goes with it
                j += 1
                continue
            if out[j].strip():
                if _indent_of(out[j]) <= indent:
                    break
            else:
                k = j
                while k < len(out) and not out[k].strip():
                    k += 1
                if k >= len(out) or _indent_of(out[k]) <= indent:
                    break
                j = k
                continue
            j += 1
        del out[i:j]
    return out


def _is_manual(expression: str) -> bool:
    """True for a human-checked AC authored as `Verify: manual ...` (or `manually ...`) - counted
    manual, never executed. Keyed on the leading token so a real command like `pnpm test`
    is unaffected."""
    toks = expression.strip().lstrip("`*_ ").split()
    return bool(toks) and toks[0].strip("`*:.,").lower() in {"manual", "manually"}


def _parse_jest_json(stdout: str) -> list[dict]:
    """Flatten `jest --json` output to [{name, ok}] over every assertion. Tolerates
    leading non-JSON noise; returns [] when no JSON object is present or it does not parse."""
    out = stdout.strip()
    start = out.find("{")
    if start < 0:
        return []
    try:
        data = json.loads(out[start:])
    except ValueError:
        return []
    asserts: list[dict] = []
    for tr in data.get("testResults", []):
        for a in tr.get("assertionResults", []):
            name = a.get("fullName") or a.get("title") or ""
            asserts.append({"name": name, "ok": a.get("status") == "passed",
                            **({"failed": True} if a.get("status") == "failed" else {})})
    return asserts


#: The reporters jest and vitest name as their own. Each only reports what the tests did.
_JEST_REPORTERS = {"default", "agent", "github-actions", "summary"}
_VITEST_REPORTERS = {"default", "basic", "agent", "minimal", "verbose", "dot", "json", "blob", "tap",
                     "tap-flat", "junit", "tree", "html", "hanging-process", "github-actions"}

#: Prints the reporters vitest resolves for this project with none asked for, `null` for one that
#: is code of the project's own. It builds them too, so one that cannot be built prints nothing.
_VITEST_REPORTERS_ASKED = '''\
import { writeSync } from 'node:fs'
process.env.TEST ??= 'true'
process.env.VITEST ??= 'true'
process.env.NODE_ENV ??= 'test'
const { createVitest } = await import('vitest/node')
const { config } = await createVitest('test', { watch: false, run: true })
const name = (r) => typeof r === 'string' ? r : Array.isArray(r) ? r[0] : null
writeSync(1, '\\nreporters=' + JSON.stringify([config.reporters ?? []].flat().map(name)) + '\\n')
process.exit(0)
'''


def _runner_says(argv: list[str], repo_root: Path, timeout: float) -> str:
    """What a node runner prints when asked about its configuration; '' where it cannot say."""
    try:
        done = subprocess.run(argv, cwd=str(repo_root), capture_output=True, text=True,
                              timeout=timeout, env=_verifier_env())  # nosec B603
    except (OSError, UnicodeDecodeError, subprocess.TimeoutExpired) as exc:
        sdlc_md.debug("runner_config", exc)
        return ""
    return done.stdout if done.returncode == 0 else ""


def _only_builtin_reporters(runner: str, repo_root: Path, timeout: float) -> bool:
    """Whether `runner` (`jest` or `vitest`), as this project configures it, reports only through
    its own reporters. A project's own reporter, or jest's `testResultsProcessor`, can fail a run
    for a reason only a line's own run shows, so such a project gets no shared run. The runner
    itself is asked (`jest --showConfig`, `createVitest`), since a configuration can come from an
    import, a preset or a plugin; one that does not answer reads as False."""
    if runner == "vitest":
        said = _runner_says(["node", "--input-type=module", "-e", _VITEST_REPORTERS_ASKED],
                            repo_root, timeout)
        found = re.search(r"^reporters=(\[.*\])$", said, re.M)
        try:
            return bool(found) and all(n in _VITEST_REPORTERS for n in json.loads(found[1]))
        except (ValueError, TypeError):
            return False
    said = _runner_says(["npx", "--no-install", "jest", "--showConfig"], repo_root, timeout)
    try:
        shown = json.loads(said[max(said.find("{"), 0):])
        settings = shown["globalConfig"]
        reporters = [r if isinstance(r, str) else r[0] for r in settings.get("reporters") or []]
        processors = [c.get("testResultsProcessor") for c in [settings, *shown.get("configs", [])]]
    except (ValueError, LookupError, TypeError, AttributeError):
        return False
    return all(r in _JEST_REPORTERS for r in reporters) and not any(processors)


def jest_batch_cache(repo_root: Path, timeout: float, pattern: str | None = None) -> list[dict]:
    """Run jest ONCE with --json and return its flattened assertions, so per-AC jest
    verifiers resolve against the result set instead of a cold `jest -t` start each. With
    `pattern`, only the tests it names run and the others are reported as skipped. Each assertion's
    `proven` says whether a green may be taken from it: the run exited 0 and collected no
    coverage. After a run with failed tests, one repeat whose `-t` leaves their names out proves
    what it passed, where it exits 0. Empty on any failure, and where the project has a reporter of
    its own (`_only_builtin_reporters`) -> callers fall back to the per-AC path."""
    if not _only_builtin_reporters("jest", repo_root, timeout):
        sdlc_md.debug("jest_batch_cache", "a reporter of the project's own, or no answer: no batch")
        return []
    asserts, code, covered = _jest_run(repo_root, timeout, pattern)
    clean = code == 0 and not covered
    for one in asserts:
        one["proven"] = clean
    failed = list(dict.fromkeys(a["name"] for a in asserts if a.get("failed")))
    if not clean and not covered and failed and pattern is None:
        rest = "|".join(_js_regex_literal(name) for name in failed)
        again, code, covered = _jest_run(repo_root, timeout, f"^(?!(?:{rest})$)")
        if code == 0 and not covered:
            passed = {a["name"] for a in again if a["ok"]} - set(failed)
            for one in asserts:
                one["proven"] = one["name"] in passed
    return asserts


def _jest_run(repo_root: Path, timeout: float,
              pattern: str | None) -> tuple[list[dict], int | None, bool]:
    """`(assertions, exit code, whether coverage was collected)` of one `jest --json` run; the
    report carries a `coverageMap` when coverage was. `([], None, False)` when it did not run.
    `--json` is the only option added: a `--silent` would hide the console from what the project
    runs."""
    try:
        result = subprocess.run(["npx", "--no-install", "jest", "--json",
                                 *(["-t", pattern] if pattern else [])], cwd=str(repo_root),
                                capture_output=True, text=True, timeout=timeout,
                                env=_verifier_env())  # nosec B603 B607
    except (FileNotFoundError, OSError, subprocess.TimeoutExpired) as exc:
        sdlc_md.debug("jest_batch_cache", exc)  # advisory: fall back to the per-AC path
        return [], None, False
    out = result.stdout
    try:
        data = json.loads(out[max(out.find("{"), 0):])
    except ValueError:
        data = {}
    return (_parse_jest_json(out), result.returncode,
            isinstance(data, dict) and data.get("coverageMap") is not None)


def _junit_cases(text: str, scope: list[str]) -> list[tuple[str, bool, float]]:
    """Flatten a pytest JUnit XML report into `(node_id, passed, seconds)` rows, keyed the way a
    Verify line addresses a test: `path/to/test_x.py::Class::test_name`.

    pytest's JUnit output carries NO `file` attribute - only a dotted `classname` such as
    `.claude.skills.sdlc-studio.scripts.tests.test_status.CensusTests`, in which the directory
    separators and the module boundary are indistinguishable. Reconstructing a path from that
    alone is ambiguous, so it is not attempted: `scope` is the list of files the run was given,
    each is converted to its dotted form once, and a testcase is attributed to the file whose
    dotted form its classname matches. Anything unmatched is dropped rather than guessed, and a
    dropped node simply falls through to its own subprocess. `seconds` is the case's recorded
    `time` (setup, call and teardown), 0.0 when absent or unreadable.
    """
    import xml.etree.ElementTree as ET  # noqa: PLC0415 - stdlib, only needed in batch mode
    try:
        root = ET.fromstring(text)  # nosec B314 - our own pytest output, not external input
    except ET.ParseError as exc:
        sdlc_md.debug("_parse_junit_xml", exc)
        return []
    dotted = {f[:-3].replace("/", "."): f for f in scope if f.endswith(".py")}
    out: list[tuple[str, bool, float]] = []
    for case in root.iter("testcase"):
        cname, name = case.get("classname") or "", case.get("name") or ""
        if not cname or not name:
            continue
        # A skip is NOT a pass. A skipped verifier proves nothing, and reporting it green is
        # the vacuous pass this whole layer exists to refuse.
        ok = not any(case.find(t) is not None for t in ("failure", "error", "skipped"))
        try:
            seconds = float(case.get("time") or 0)
        except ValueError:
            seconds = 0.0
        for dot, path in dotted.items():
            if cname == dot:                       # module-level test function
                out.append((f"{path}::{name}", ok, seconds))
            elif cname.startswith(dot + "."):      # class-based test
                out.append((f"{path}::{cname[len(dot) + 1:]}::{name}", ok, seconds))
    return out


def _parse_junit_xml(text: str, scope: list[str]) -> dict[str, bool]:
    """`{node_id: passed}` from a pytest JUnit XML report; see `_junit_cases`."""
    return {node: ok for node, ok, _ in _junit_cases(text, scope)}


def _batchable_pytest_target(verifier: str) -> str | None:
    """The node a `pytest <node>` verifier names; None for another verb, a bare `pytest`, or a
    line carrying flags or several targets, which each run as their own subprocess."""
    head, _, tail = verifier.strip().partition(" ")
    target = tail.strip()
    if head.lower() != "pytest" or not target or target[0] in "-@" or " " in target:
        return None
    return target


def _batch_lines(paths: list[Path], allow_shell: bool, allow_external: bool) -> list[str]:
    """Every Verify line of the stories in `paths` that `refusal` lets run."""
    return [line for path in paths for text in (_read_body(path),)
            for block in criteria_blocks(text) for line in block.verifiers
            if not refusal(text, line, path=path, allow_shell=allow_shell,
                           allow_external=allow_external)]


def pytest_batch_targets(paths: list[Path], *, allow_shell: bool = True,
                         allow_external: bool = False) -> list[str]:
    """The node every bare `pytest <node>` verifier in `paths` names, once per Verify line that may
    run, so the length is the number a batch can answer (the release lane prints it)."""
    return [target for line in _batch_lines(paths, allow_shell, allow_external)
            if (target := _batchable_pytest_target(line))]


#: The usual ways a test module or a conftest.py skips, deselects or does not collect a test.
_MAY_NOT_RUN = re.compile(r"SkipTest|skipTest|importorskip|\bskip(?:if|If|Unless)?\s*\(|\.skip\b"
                          r"|import[^\n]*\bskip\b|\b__test__\b|\bcollect_ignore|\bpytest_(?:collect"
                          r"|ignore|runtest|pycollect|deselected|configure|generate)|\bpytest_plugins\b")


def _skip_in_sight(test_file: str, root: Path) -> bool:
    """Whether the test file or a `conftest.py` above it shows a way CI could have passed over a
    test: a file name pytest does not collect, the bare word `skip` in the file, or one of
    `_MAY_NOT_RUN` in a `conftest.py`. Unreadable reads as True. A False proves nothing: a skip in
    an imported helper, a pytest setting or the job's own flags is not looked for."""
    path = root / test_file
    if not re.fullmatch(r"test_.*\.py|.*_test\.py", path.name):
        return True
    text = sdlc_md.read_text_safe(path, None)
    if text is None or re.search("skip", text, re.I) or _MAY_NOT_RUN.search(text):
        return True
    above = [sdlc_md.read_text_safe(d / "conftest.py", None) for d in path.parents
             if (d == root or root in d.parents) and (d / "conftest.py").is_file()]
    return any(text is None or _MAY_NOT_RUN.search(text) for text in above)


def _collected_classes(text: str) -> set[str]:
    """The top-level classes pytest collects by its defaults: named `Test...` with no constructor,
    or with a base whose name ends in `TestCase`."""
    out = set()
    for node in ast.parse(text).body:
        if not isinstance(node, ast.ClassDef):
            continue
        made = any(isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef))
                   and sub.name in ("__init__", "__new__") for sub in node.body)
        case = any(ast.unparse(base).endswith("TestCase") for base in node.bases)
        if case or (node.name.startswith("Test") and not made and not node.bases):
            out.add(node.name)
    return out


def _tests_ci_names(test_file: str, root: Path) -> set[str]:
    """The addresses of the tests a default pytest run collects from `test_file`: `name` or
    `Class::name`; empty when a skip is in sight (`_skip_in_sight`) or the file does not parse."""
    text = sdlc_md.read_text_safe(root / test_file, None) or ""
    try:
        nodes = _ast_nodes(text) or {}
        if not nodes or _skip_in_sight(test_file, root):
            return set()
        classes = _collected_classes(text)
    except ValueError:   # a NUL byte, which some Python versions refuse this way
        return set()
    return {n for n in nodes if n.rsplit("::", 1)[-1].startswith("test")
            and ("::" not in n or n.split("::", 1)[0] in classes)}


def story_tests_defined(path: Path, root, nodes: dict | None = None, project=None) -> bool:
    """Whether the criteria of `path` can be taken from a green run of the test files they name.

    True only when every criterion has a Verify line, each line names its test files
    (`story_reach.Project.line_files`), the test it selects is in them and no skip is in sight,
    and no criterion records an author's `Verified:` value that is not a positive one. A pytest
    node must hold a test a default run of its file collects (`_tests_ci_names`), `-k` must
    select one, `-m` is not read, and a pytest configuration over the file that ignores, deselects or
    marks tests out answers False. A vitest or jest line's name must be in the title of a test its
    files hold plainly (`story_reach.Project.test_named`), under a runner configuration that
    selects nothing. The files are parsed and never collected, so
    anything only the runner could resolve answers False: an inherited method, a parametrised
    id, a file that does not parse. It is no proof that CI ran the test: a skip can sit where
    this does not look. That is why no tag passes on a reference (`gate.py --release --full`
    takes none, and `release_cut.tag_check` refuses a green that did). `nodes` keeps each file's
    tests across calls, and `project` the files' listing."""
    from lib import story_reach  # noqa: PLC0415 - it reads this module's line parsers
    nodes = {} if nodes is None else nodes
    project = story_reach.Project(root) if project is None else project
    blocks = criteria_blocks(_read_body(path))
    for block in blocks:
        recorded = (block.verified_state or "").strip().lower()
        if not block.verifiers or (recorded and recorded not in sdlc_md.VERIFIED_POSITIVE):
            return False
        for line in block.verifiers:
            files = project.line_files(line)[0]
            if not files:
                return False
            head, _, tail = line.strip().partition(" ")
            if head.lower() != "pytest":
                if not project.test_named(files, story_reach.node_line(line)[2]):
                    return False
                continue
            words, keywords, marked = story_reach.pytest_words(tail)
            if marked or project.pytest_narrowed(files):
                return False
            for target in words:
                test_file, _, address = target.partition("::")
                if test_file not in nodes:
                    nodes[test_file] = _tests_ci_names(test_file, Path(root).resolve())
                # A node selects itself and, for a class, its methods; a bare file selects all.
                selected = [name for name in nodes[test_file]
                            if not address or name == address or name.startswith(address + "::")]
                if keywords:
                    selected = [n for n in selected if _k_selects(keywords[-1], [n])]
                if not selected:
                    return False
    return bool(blocks)


def pytest_verifier_files(paths: list[Path], **allowed: bool) -> list[str]:
    """The distinct test FILES the `pytest` verifiers in `paths` name.

    The batch run is scoped to exactly these, never to the repo root. A bare `pytest .` here
    collects benchmark fixtures that fail at import, so an unscoped batch returns nothing and
    every verifier falls back to its own subprocess - the slowness stays and the batch silently
    does nothing. Scoping to the named files also keeps this project-agnostic: no test directory
    is hardcoded, and a project whose tests live elsewhere batches just as well.
    """
    return list(dict.fromkeys(t.split("::", 1)[0] for t in pytest_batch_targets(paths, **allowed)))


def pytest_batch_collected(nodes: dict[str, bool]) -> set[str]:
    """The test FILES the batch run actually collected, derived from the node ids it produced.

    This is what lets an ABSENT node be judged without a subprocess. If a file collected and a
    node in it is not in the cache, that node does not exist - which is exactly the verdict the
    per-AC path reaches via pytest's exit code 4 (no collection), reported as VACUOUS rather
    than as a plain failure because the remedy differs: re-point the Verify line, do not debug
    code that did not break. If the file did NOT collect, nothing is known and the verifier must
    still run for itself.
    """
    return {n.split("::", 1)[0] for n in nodes}


class PytestBatch(dict):
    """`{node_id: passed}` from one batch run, with what a reader needs to judge it.

    A dict, so a caller that reads a node's result reads it as before. `reason` says why the
    batch resolved nothing ('' once it holds a node), `seconds` is its wall-clock, `ceiling` the
    per-verifier ceiling each node's recorded `durations` entry is held to, `batch_ceiling` the
    batch's own, `phases` the names of the `pytest_batch_argv` phases it ran, and `resolved`
    counts the verifier lines `resolve_pytest_from_cache` answered from it.
    """

    def __init__(self, nodes: dict[str, bool] | None = None, *, reason: str = "",
                 seconds: float = 0.0, ceiling: float | None = None,
                 batch_ceiling: float | None = None, durations: dict[str, float] | None = None,
                 phases: tuple[str, ...] = (), unproven: set[str] | None = None) -> None:
        super().__init__(nodes or {})
        # Nodes that passed in a run no green may be taken from; a copy keeps them.
        self.unproven = set(getattr(nodes, "unproven", ()) if unproven is None else unproven)
        self.reason = reason
        self.seconds = seconds
        self.ceiling = ceiling
        self.batch_ceiling = batch_ceiling
        self.durations = durations or {}
        self.phases = phases
        self.resolved = 0


def _xdist_args(repo_root: Path, probe: str, seconds: float) -> list[str] | None:
    """`-n auto`, plus `--maxschedchunk=1` where it is taken (one test per hand-out, so a class
    of heavy tests is not queued on one worker), when the `pytest` the batch runs takes them
    under this workspace's configuration; None otherwise. The hand-out `gate.run_tests_plan`
    gives a commit's selection.

    Asked of that `pytest` itself, never of this interpreter: a collect-only run of the one
    test file `probe` with the options, which it refuses (exit 4) when no plugin it loads knows
    them. `--version` is no probe: pytest answers it with exit 0 beside an option it does not know.
    The batch runs the `pytest` on PATH, as each criterion's own spawn does, and that one may
    lack pytest-xdist, be a wrapper passing `-p no:xdist`, or read a project configuration that
    disables it. Each then gets one serial run rather than a refused `-n`. `seconds` bounds each
    probe."""
    for chunk in (["--maxschedchunk=1"], []):
        try:
            rc = subprocess.run(["pytest", "-q", "--co", "--continue-on-collection-errors",
                                 "-n", "0", *chunk, probe], cwd=str(repo_root),
                                capture_output=True, timeout=max(seconds, 0.001),
                                check=False).returncode  # nosec B603 B607
        except (OSError, subprocess.TimeoutExpired) as exc:
            sdlc_md.debug("_xdist_args", exc)
            return None
        if rc in (0, 1, 5):
            return ["-n", "auto", *chunk]
    return None


#: The plugin each phase of a split batch loads with `-p`, written beside its reports. It keeps
#: the tests whose own `serial_only` mark matches the phase, read from each collected test by a
#: `trylast` hook, after a conftest's hooks and a project plugin's have run, so a mark either
#: applies counts as one written above the test. No `-m` reaches the command line, where it
#: would replace the mark expression the project's own configuration gives. The parallel phase
#: writes the files of the tests it held back, one list per worker, and the serial phase runs
#: those files. A hook that runs as the session ends can fail a run for what it saw the tests do,
#: which a worker sees and the process that gives the exit code does not. Where the project or a
#: plugin has one, the parallel phase runs nothing and says so (`serial`), and the batch is serial.
_PHASE_PLUGIN = '''\
"""verify_ac.py's pytest batch, one phase: keep each test where "marked serial_only" is {serial}."""
from pathlib import Path

import pytest

SERIAL = {serial!r}
HELD = {held!r}
# Hooks that need no serial run; `__channelexec__` is the module xdist's worker runs as.
KNOWN = ("_pytest", "xdist", "__channelexec__", "pytest_cov", "_hypothesis_pytestplugin",
         "_sdlc_batch_coverage")


def ends_the_run(config):
    return any((getattr(impl.function, "__module__", None) or "").partition(".")[0] not in KNOWN
               for hook in (config.hook.pytest_sessionfinish, config.hook.pytest_terminal_summary)
               for impl in hook.get_hookimpls())


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(config, items):
    if HELD and ends_the_run(config):
        Path(HELD, "serial").touch()
        items[:] = []
        return
    keep, held = [], []
    for item in items:
        serial = item.get_closest_marker("serial_only") is not None
        (keep if serial is SERIAL else held).append(item)
    if not held:
        return
    config.hook.pytest_deselected(items=held)
    items[:] = keep
    if HELD:
        worker = getattr(config, "workerinput", {{}}).get("workerid", "main")
        Path(HELD, worker + ".txt").write_text(
            "".join(str(getattr(item, "path", None) or item.fspath) + "\\n" for item in held),
            encoding="utf-8")
'''


#: The plugin every phase loads with `-p`: it records, from each pytest process, whether
#: pytest-cov was asked to collect, on the command line, in `addopts` or by a conftest, and how the
#: process ended. A process starts as `failed`, is `ran` once its session finished, and is `clean`
#: only once `pytest_cmdline_main` returned 0, or 5 from a process that ran no test, with a session
#: whose exit status, `shouldfail` and `shouldstop` said nothing was wrong: the exit code of a run
#: across workers does not show every way a worker's session failed, and pytest-xdist 3.5 does not
#: pass either mark on. Its wrapper of that hook is registered after the first conftests are
#: loaded, so it is outside theirs.
_COVERAGE_PLUGIN = '''\
"""verify_ac.py's pytest batch: record whether a green may be taken from this run."""
import os
from pathlib import Path

import pytest


FAILED = []
RAN = []


def pytest_runtest_logreport(report):
    RAN.append(True)


def covering(config):
    option = config.option
    return bool(getattr(option, "cov_source", None)) and not getattr(option, "no_cov", False)


@pytest.hookimpl(hookwrapper=True)
def pytest_load_initial_conftests(early_config):
    yield
    early_config.pluginmanager.register(Outermost())


class Outermost:
    @pytest.hookimpl(hookwrapper=True, tryfirst=True)
    def pytest_cmdline_main(self, config):
        outcome = yield
        # a raise from any hook or cleanup of the run arrives here
        if covering(config):
            record("coverage")
        elif RAN and not outcome.excinfo and outcome.get_result() == 5:
            record("failed")        # 5 says no test was collected, so a hook set it
        elif not outcome.excinfo and outcome.get_result() in (0, 5) and not FAILED:
            record("clean")


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config):
    record("failed")


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus):
    if exitstatus not in (0, 5) or session.shouldfail or session.shouldstop:
        FAILED.append(exitstatus)
    # said now too, for a lone process that ends before pytest returns
    record("coverage" if covering(session.config) else "ran")


def record(said):
    Path({seen!r}, str(os.getpid())).write_text(said, encoding="utf-8")
'''


def _run_said(tmp: Path) -> list[str]:
    """What each process of the phase since the last call recorded, one entry a process; the
    records are cleared."""
    records = list((tmp / "coverage").iterdir())
    said = [sdlc_md.read_text_safe(f) for f in records]
    for record in records:
        record.unlink()
    return said


def _phase_plugins(tmp: Path) -> dict[str, str]:
    """Write a split batch's two phase plugins into `tmp` and return the environment its phases
    run in: this one, with `tmp` first on PYTHONPATH, so a batch that runs inside another
    batch's test loads its own plugins rather than the outer one's."""
    (tmp / "held").mkdir()
    (tmp / "coverage").mkdir()
    (tmp / "_sdlc_batch_coverage.py").write_text(
        _COVERAGE_PLUGIN.format(seen=str(tmp / "coverage")), encoding="utf-8")
    for phase, serial, held in (("parallel", False, str(tmp / "held")),
                                ("serial_only", True, None)):
        (tmp / f"_sdlc_batch_{phase}.py").write_text(
            _PHASE_PLUGIN.format(serial=serial, held=held), encoding="utf-8")
    path = os.environ.get("PYTHONPATH")
    return {**os.environ, "PYTHONPATH": os.pathsep.join([str(tmp)] + ([path] if path else []))}


def _held_files(tmp: Path, repo_root: Path, scope: list[str]) -> list[str]:
    """The files in `scope`, in its order, that hold a test the parallel phase held back."""
    held = {Path(line).resolve() for f in sorted((tmp / "held").glob("*.txt"))
            for line in (sdlc_md.read_text_safe(f) or "").splitlines() if line}
    return [f for f in scope if (repo_root / f).resolve() in held]


def pytest_batch_argv(phase: str, files: list[str], xdist: list[str] | None = None) -> list[str]:
    """One batch phase's pytest argv over `files`.

    `serial` is one run of everything with no worker and no plugin: the batch whose `pytest`
    does not take `-n`. `parallel` runs across the cores with `xdist`'s arguments, its phase plugin
    holding back every `serial_only` test, and `serial_only` then runs those tests with no
    worker over the files that hold them. `gate.run_tests_plan` splits a commit's selection
    the same way, but with `-m` and over the files whose text names the marker.

    `--continue-on-collection-errors` keeps one file that fails to import from aborting the run:
    whatever collects is cached and the rest falls through to its own subprocess, so uncached
    never means green, only unbatched. pytest.ini pins `--import-mode=importlib`, so this repo's
    two `tests` packages collect in one session.
    """
    base = ["pytest", "-q", "--tb=no", "--continue-on-collection-errors"]
    if phase == "serial":
        return base + files
    workers = (xdist or []) if phase == "parallel" else []
    return base + workers + ["-p", f"_sdlc_batch_{phase}"] + files


def _phase_error(sink: Path) -> str:
    """` (<line>)`: the last line of a failed phase's output holding `error` in any case, else
    its last line; '' when it printed nothing. pytest ends a refused command line with its
    `inifile:` and `rootdir:` lines, so the last line alone says where it ran, not what it
    refused."""
    lines = [ln.strip() for ln in (sdlc_md.read_text_safe(sink) or "").splitlines() if ln.strip()]
    if not lines:
        return ""
    return f" ({next((ln for ln in reversed(lines) if 'error' in ln.lower()), lines[-1])[:160]})"


def _run_phase(argv: list[str], cwd: Path, sink: Path, seconds: float,
               env: dict[str, str] | None = None) -> int | None:
    """Run one phase with its output in `sink` and return its exit code, or None when it outlived
    `seconds`, its whole process group then killed.

    A file, not a pipe: xdist workers inherit the output, so reading a pipe to EOF waits on every
    worker, including those a killed controller orphans. The group is the child's pid
    (`start_new_session`), captured while it lives, and it is killed on every exit."""
    with sink.open("w", encoding="utf-8") as out:
        proc = subprocess.Popen(argv, cwd=str(cwd), stdout=out, stderr=subprocess.STDOUT,
                                env=_verifier_env(env), start_new_session=True)  # nosec B603 B607
        try:
            return proc.wait(timeout=max(seconds, 0.001))
        except subprocess.TimeoutExpired:
            return None
        finally:
            with contextlib.suppress(ProcessLookupError, PermissionError, OSError):
                os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()


def pytest_batch_cache(repo_root: Path, timeout: float, targets: list[str] | None = None, *,
                       batch_timeout: float | None = None) -> PytestBatch:
    """Run the verifiers' tests ONCE and return `{node_id: passed}`, so per-AC pytest verifiers
    resolve against one result set instead of a cold process start each.

    `targets` are the test files, or node ids, the verifiers name; the run is scoped to the
    distinct files among them that exist. It runs in `pytest_batch_argv`'s phases: one serial
    run, or, when `_xdist_args` finds the `pytest` it runs takes `-n`, a parallel phase and then
    a `serial_only` phase over the files whose tests the first held back, if any. A project with a
    hook that can fail the run as it ends gets the serial run (`_PHASE_PLUGIN`). Each phase
    writes its own JUnit report, merged: a node reported twice keeps the worse verdict and the
    longer duration.

    Two ceilings, held apart. `batch_timeout` bounds the whole batch, every phase together
    (default: `timeout`). `timeout` is the per-verifier ceiling each node is held to: a node
    whose recorded duration exceeds it reads as a timeout (`resolve_pytest_from_cache`), as its
    own spawn would.

    A green is taken from the batch only when every phase exited 0 (or 5, with no test run),
    none collected coverage and every process of a phase recorded a clean end (`_COVERAGE_PLUGIN`);
    a phase that left one record is one process, judged by its exit code, whatever the phase is
    called. After a phase with failures, the phases run once more over the
    files that loaded, deselecting every node that did not pass, and prove what passes there where
    they all exit 0. A node not proven is in `unproven`, and its line runs alone.

    Empty, with `reason` set, when the batch timed out, could not start, exited with a code that
    is not a test verdict (0, 1 or 5) or with no report, or reported none of the named tests, so
    every caller falls back to the authoritative per-AC subprocess. A batch that silently
    resolved nothing would turn the release gate green by running nothing. One failed phase
    empties the whole batch: a node the other phase reported would make its file read as
    collected, and a node missing from a collected file reads as a test that does not exist.
    """
    ceiling = timeout if batch_timeout is None else batch_timeout
    started = time.monotonic()
    ran: list[str] = []

    def batch(nodes=None, durations=None, reason="", unproven=None):
        return PytestBatch(nodes, reason=reason, seconds=time.monotonic() - started,
                           ceiling=timeout, batch_ceiling=ceiling, durations=durations,
                           phases=tuple(ran), unproven=unproven)

    files = dict.fromkeys(t.split("::", 1)[0] for t in (targets or []))
    scope = [f for f in files if (repo_root / f).is_file()]
    if not scope:
        return batch(reason="none of the named test files exists" if files
                     else "no pytest verifier names a test")
    xdist = _xdist_args(repo_root, scope[0], ceiling)

    def phases(tmp: Path, env: dict, over: list[str], extra: list[str],
               ran: list[str]) -> str | tuple[dict, dict, bool, bool, bool]:
        """The phases over `over`: why they gave nothing, else `(nodes, durations, whether every
        one exited 0 or 5, whether one collected coverage, whether their records allow a
        green)`."""
        nodes: dict[str, bool] = {}
        durations: dict[str, float] = {}
        green, covered, clean = True, False, True
        phase, phase_files = ("parallel" if xdist else "serial"), over
        while phase_files:
            ran.append(phase)
            report, sink = tmp / f"junit-{phase}.xml", tmp / f"out-{phase}.txt"
            report.unlink(missing_ok=True)
            argv = pytest_batch_argv(phase, phase_files, xdist)
            left = ceiling - (time.monotonic() - started)
            try:
                rc = _run_phase(argv[:1] + [f"--junit-xml={report}", "-p", "_sdlc_batch_coverage",
                                            *extra] + argv[1:], repo_root, sink, left, env)
            except OSError as exc:
                sdlc_md.debug("pytest_batch_cache", exc)
                return f"pytest could not start ({exc})"
            if rc is None:
                return f"timed out at its {ceiling:g}s ceiling in the {phase} phase"
            if rc not in (0, 1, 5) or not report.is_file():
                return f"the {phase} phase exited {rc} with no usable report" + _phase_error(sink)
            green = green and rc != 1
            said = _run_said(tmp)
            covered = covered or "coverage" in said
            # the exit code speaks for a lone process, so reaching its session's end is enough;
            # counted from the records, since `addopts` can give a phase workers of its own
            allowed = {"clean", "ran"} if len(said) == 1 else {"clean"}
            clean = clean and bool(said) and set(said) <= allowed
            cases = _junit_cases(sdlc_md.read_text_safe(report) or "", over)
            # a hook's 5 as pytest closes is past the record; a module's skip names no case here
            clean = clean and not (rc == 5 and cases)
            for node, ok, seconds in cases:
                nodes[node] = nodes.get(node, True) and ok
                durations[node] = max(durations.get(node, 0.0), seconds)
            phase, phase_files = "serial_only", (_held_files(tmp, repo_root, over)
                                                 if phase == "parallel" else [])
        return nodes, durations, green, covered, clean

    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        env = _phase_plugins(tmp)
        first = phases(tmp, env, scope, [], ran)
        if (tmp / "held" / "serial").exists():
            xdist = None
            first = phases(tmp, env, scope, [], ran)
        if isinstance(first, str):
            return batch(reason=first)
        nodes, durations, green, covered, clean = first
        if not nodes:
            return batch(reason="its report named none of the verifiers' tests")
        passed = {n for n, ok in nodes.items() if ok}
        proven = passed if green and clean else set()
        if not green and not covered and passed:
            for record in (tmp / "held").iterdir():
                record.unlink()
            loaded = [f for f in scope if f in pytest_batch_collected(nodes)]
            again = phases(tmp, env, loaded,
                           [f"--deselect={n}" for n, ok in nodes.items() if not ok], [])
            if not isinstance(again, str) and again[2] and again[4]:
                proven = {n for n, ok in again[0].items() if ok}
    return batch(nodes, durations, unproven=passed - proven)


def resolve_pytest_from_cache(verifier: str, nodes: dict[str, bool],
                              collected: set[str] | None = None) -> VerifierResult | None:
    """Resolve a `pytest <node>` verifier against one cached run.

    None when the verb is not pytest, when the line carries flags rather than a bare node id, or
    when the node is ABSENT from the cache - and that last case matters most. An unknown node is
    exactly the deleted-target case the per-AC path reports as VACUOUS, so it must fall through
    to the authoritative subprocess rather than be reported as a pass or a plain failure here.

    A target that is no single test (a class, a module, a parametrised function) is never a
    JUnit case, so it is judged by the cached cases under it: green only when every one passed,
    and otherwise left to its own subprocess, since pytest passes a run with a skip beside a pass
    and the cache cannot tell a skip from a failure.

    A target whose recorded duration (summed over its cases, which its own spawn runs one after
    another) exceeds the batch's per-verifier `ceiling` reads as a timeout (exit 124), the
    verdict its own spawn reaches, whatever the tests returned: a batch ceiling above the
    per-verifier one must not let a slow criterion read green. Each answer is counted on a
    `PytestBatch`'s `resolved`.
    """
    result = _resolve_pytest_node(verifier, nodes, collected)
    if result is not None and isinstance(nodes, PytestBatch):
        nodes.resolved += 1
    return result


def _batch_cases(target: str, nodes: dict[str, bool]) -> list[str]:
    """The batch's nodes `target` selects: itself, else each case and test under it."""
    return ([target] if target in nodes else
            [n for n in nodes if n.startswith((f"{target}::", f"{target}["))])


def may_price(exit_code: object, kind: object, vacuous: object, partly_skipped: object) -> bool:
    """Whether a run's time may price its line. The one rule, for `run_ms` here and for the
    failure rows the test budget reads back: the run judged the line (exit 0 or 1, not refused)
    and ran every test it selected. A `recorded-not-verified` row is refused too: it names the
    criterion's first line and holds its last line's time."""
    return (exit_code in (0, 1) and kind not in ("blocked", "invalid", "recorded-not-verified")
            and not vacuous and not partly_skipped)


def _run_millis(verifier: str, result: VerifierResult, batched: bool,
                batch: object = None) -> int:
    """The milliseconds a line's run took, or 0 where there is none to keep: it was not judged
    (a timeout, a refusal, a runner that never ran), it ran nothing or skipped some, or a batch
    answered it (`batched`) without a time. `batch` is the pytest batch that answered it, whose
    own seconds for the nodes are used where the line passed (it cannot tell a red from a
    skip)."""
    if not may_price(result.exit_code, result.kind, result.vacuous, result.partly_skipped):
        return 0
    if not batched:
        return max(1, result.duration_ms)     # it did run, however quickly
    if not (result.ok and isinstance(batch, PytestBatch)):
        return result.duration_ms
    cases = _batch_cases(_batchable_pytest_target(verifier) or "", batch)
    return round(1000 * sum(batch.durations.get(n, 0.0) for n in cases))


def _resolve_pytest_node(verifier: str, nodes: dict[str, bool],
                         collected: set[str] | None) -> VerifierResult | None:
    """`resolve_pytest_from_cache`'s answer, uncounted."""
    target = _batchable_pytest_target(verifier)
    if target is None:
        return None  # another verb, flags or several targets: let the subprocess own it
    cases = _batch_cases(target, nodes)
    seconds = sum(getattr(nodes, "durations", {}).get(n, 0.0) for n in cases)
    ceiling = getattr(nodes, "ceiling", None)
    if cases and ceiling is not None and seconds > ceiling:
        return VerifierResult(False, "pytest", BATCH_TIMEOUT_EXIT, "",
                              f"timeout - the batch recorded {seconds:.1f}s for {target}, past "
                              f"the {ceiling:g}s per-verifier ceiling its own run is held to",
                              int(seconds * 1000))
    if cases and all(nodes[n] for n in cases) and set(cases) & getattr(nodes, "unproven", set()):
        return None  # it passed in a run no green is taken from: its own run answers
    if cases != [target] and cases:
        if not all(nodes[n] for n in cases):
            return None  # a fail or a skip under it: its own run says which
        return VerifierResult(True, "pytest", 0, "", "", 0)
    ok = nodes.get(target)
    if ok is None:
        # Absent from the cache. If its file COLLECTED, the node genuinely does not exist and
        # the answer is known: vacuous, the same verdict the subprocess reaches on exit 4.
        # If the file did not collect, nothing is known - fall through and let it run.
        if collected and target.split("::", 1)[0] in collected:
            return VerifierResult(
                False, "pytest", 4, "",
                f"no such test node: {target} - the batch collected its file and the node is "
                f"not in it, so the verifier names a test that does not exist", 0,
                vacuous=True)
        return None
    # The cache records pass / not-pass, and a skip is not a pass, so a red test and a
    # skipped one are indistinguishable here. Calling both a "failure" sent the reader to
    # debug code that may never have run, so the verdict says only what is known.
    return VerifierResult(ok, "pytest", 0 if ok else 1, "",
                          "" if ok else f"cached pytest run for {target} did not pass "
                                        "(failed, errored, or skipped)", 0)


def resolve_jest_from_cache(verifier: str, asserts: list[dict]) -> VerifierResult | None:
    """Resolve a `jest <pattern>` verifier against cached assertions, mirroring `jest -t`:
    pass iff >=1 assertion name MATCHES the pattern as a regex and all matching pass. None when
    the verb is not jest, when the pattern will not compile, or when nothing matches -> the
    caller runs the authoritative per-AC subprocess.

    The pattern is a regex, not a substring. `jest -t` is `testNamePattern`, so `total$` selects
    "renders the total" and not "renders the totals" - selecting by containment computes the
    verdict over a DIFFERENT set of tests from the one jest would run, and under `--release`
    this cache stands in for the authoritative run in a blocking lane. A pattern Python cannot
    compile is not a verdict either: fall through and let the subprocess answer, rather than
    guess with the wrong matcher.
    """
    head, _, tail = verifier.strip().partition(" ")
    if head.lower() != "jest" or not tail:
        return None
    try:
        if _node_runner_args("jest", tail) is not None:
            return None  # a file-and-name line: the cache holds no file to restrict it to
    except ValueError:
        return None
    pat = tail.strip().strip('"\'')
    try:
        rx = re.compile(pat, re.IGNORECASE)     # as `jest -t` reads it
    except re.error as exc:
        sdlc_md.debug("jest_cache_pattern", exc)
        return None
    matches = [a for a in asserts if rx.search(a["name"])]
    if not matches:
        return None
    ok = all(a["ok"] for a in matches)
    if ok and not all(a.get("proven", True) for a in matches):
        return None
    return VerifierResult(ok, "jest", 0 if ok else 1, "",
                          "" if ok else f"cached jest failure for {pat!r}", 0)


def node_runner_words(verifier: str) -> tuple[str, str] | None:
    """`(runner, arguments)` for a `vitest` or `jest` verb line, or the shell line
    `shell npx vitest run ...`, else None. A shell line with a variable or an expansion is not
    read; an operator stays in the arguments as its own word."""
    head, _, tail = verifier.strip().partition(" ")
    head = head.lower()
    if head in _NODE_RUNNERS:
        return (head, tail) if tail.strip() else None
    if head != "shell" or re.search(r"[$`\\]", tail):
        return None
    lexer = shlex.shlex(tail, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    try:
        tokens = list(lexer)
    except ValueError:
        return None
    if tokens[:1] == ["npx"]:
        tokens = tokens[1:]
        if tokens[:1] == ["--no-install"]:
            tokens = tokens[1:]
    if tokens[:2] != ["vitest", "run"] or not tokens[2:]:
        return None
    return "vitest", shlex.join(tokens[2:])


def vitest_criterion(verifier: str) -> tuple[str, str] | None:
    """`(file, name)` for a Verify line that runs one named test of one vitest file, else None.

    Two spellings are read: `vitest <file> -t "<name>"` and the shell line
    `shell npx vitest run <file> -t "<name>"`. Anything else, such as the bare form, a line with
    flags, several files, a pipe or a variable, is not read, so it runs on its own."""
    found = node_runner_words(verifier)
    if found is None or found[0] != "vitest":
        return None
    try:
        named = _node_runner_args(*found)
    except ValueError:
        return None
    if named is None:
        return None
    rest, name = named
    file = rest[0].removeprefix("./") if len(rest) == 1 else "-"
    if file[:1] == "-":     # after the prefix goes, since the batch passes the file bare
        return None
    return file, name


class NameOnly(str):
    """The name of a `vitest "<name>"` line, in the place where a batch target holds its file:
    the batch answers it from a run over the whole suite, not over named files."""


def vitest_name(verifier: str) -> str | None:
    """The name of a `vitest "<name>"` line a shared run can answer, else None. Left to their own
    run: a name whose regex meaning differs from its text, since its own run reads it as a regex;
    one holding a newline; and one that starts with `-`."""
    head, _, tail = verifier.strip().partition(" ")
    if head.lower() != "vitest":
        return None
    try:
        if _node_runner_args("vitest", tail) is not None:
            return None
    except ValueError:
        return None
    name = tail.strip().strip("\"'")        # the name as `_build_command` reads it
    if not name or name.startswith("-") or _JS_REGEX_SPECIAL.search(name) or "\n" in name or "\r" in name:
        return None
    return name


def vitest_batch_targets(paths: list[Path], *, allow_shell: bool = True,
                         allow_external: bool = False) -> list[tuple[str, str]]:
    """Every `(file, name)` the vitest batch can answer in these stories, once per Verify line.
    The name is "" for a `shell` line that runs one whole file. A name-only line is
    `(NameOnly(name), "")`, and there is none unless at least two such lines were found: one
    line costs no more to run alone."""
    from lib import story_reach  # noqa: PLC0415 - it reads this module's line parsers
    targets, names = [], []
    for line in _batch_lines(paths, allow_shell, allow_external):
        if found := vitest_criterion(line):
            targets.append(found)
        elif file := story_reach.whole_file(line):
            targets.append((file, ""))
        elif name := vitest_name(line):
            names.append((NameOnly(name), ""))
    return targets + (names if len(names) > 1 else [])


#: The most bytes of names one shared run is handed: Linux takes 128 KiB in one argument, and a
#: Windows command line, run through `npx.cmd`, about 8,000 characters.
_SHARED_PATTERN_BYTES = 7_000 if os.name == "nt" else 100_000


def vitest_batch_cache(repo_root: Path, files: list[str], timeout: float,
                       name: str | None = None) -> list[dict]:
    """The batched vitest runs for the targets `vitest_batch_targets` found. One run over the
    named test files, for the tests that hold `name` where one is given, is flattened to
    `{file, name, status}` rows (see `_vitest_run`). The `NameOnly` entries among `files` are
    answered by a second run over the whole suite (`_vitest_shared`), held in
    `VitestBatch.names`.

    Empty where the project has a reporter of its own (`_only_builtin_reporters`): the report
    these runs ask for takes the place of the project's reporters, so one that fails a run would
    not run. A green is taken only from a run that is `green`. After one with failures, the files that had
    none run once more, and where that run is `green` their files are `proven` too."""
    if files and not _only_builtin_reporters("vitest", repo_root, timeout):
        outside_text.tell(
            "batch: this project's vitest has a reporter of its own, or could not say which it "
            "has, so each vitest line runs alone",
            to=sys.stderr)
        return VitestBatch()
    names = [str(f) for f in files if isinstance(f, NameOnly)]
    files = [f for f in files if not isinstance(f, NameOnly)]
    pattern = _js_regex_literal(name) if name else None
    rows = _vitest_run(repo_root, files, pattern, timeout) if files else VitestBatch()
    if rows.repeatable:
        failed = [rel.lower() for rel in rows.failed_files()]
        left = [f for f in files if not any(f.lower() in rel for rel in failed)]
        if failed and left:
            again = _vitest_run(repo_root, left, pattern, timeout)
            if again.green:
                rows.proven = set(again.files)
    if names:
        rows.names = _vitest_shared(repo_root, names, timeout)
    return rows


def _vitest_shared(repo_root: Path, names: list[str], timeout: float) -> dict[str, bool]:
    """`{name: green}` for the name-only lines one run over the whole suite can settle. No file
    is named, so vitest picks the files, and `-t` is an alternation of the names. A name is red
    when any row whose title holds it failed, and green when one passed, none failed and the run
    is `green`. After a run with failures, the names that had none run once more, and that run
    answers their greens where it is `green`. Any other name is left out, and its line runs alone:
    so is one that only one of the two ways vitest joins a `describe` to its test holds. Names
    that together pass `_SHARED_PATTERN_BYTES` are split into several runs, each over the whole
    suite. A run that times out or gives no report answers nothing."""
    chunks: list[list[str]] = [[]]
    size = 0
    for name in names:
        cost = len(name.encode("utf-8")) + 3        # `(`, `)` and `|`
        if chunks[-1] and size + cost > _SHARED_PATTERN_BYTES:
            chunks.append([])
            size = 0
        chunks[-1].append(name)
        size += cost
    answers: dict[str, bool] = {}

    def run(chunk: list[str]) -> "VitestBatch":
        return _vitest_run(repo_root, [], "|".join(f"({n})" for n in chunk), timeout)

    def hits(rows: list[dict], name: str) -> list[dict] | None:
        if any((name in r["name"]) != (name in r.get("path", r["name"])) for r in rows):
            return None
        return [r for r in rows if name in r["name"]]

    def passed(rows: "VitestBatch", name: str) -> bool:
        return rows.green and any(r["status"] == "passed" for r in hits(rows, name) or [])

    for chunk in chunks:
        rows = run(chunk)
        left = []
        for name in chunk:
            found = hits(rows, name)
            if found is None:
                continue
            if any(r["status"] == "failed" for r in found):
                answers[name] = False
            elif passed(rows, name):
                answers[name] = True
            else:
                left.append(name)
        if rows.repeatable and rows.failed_files() and left:
            again = run(left)
            answers.update({name: True for name in left if passed(again, name)})
    return answers


def _vitest_run(repo_root: Path, files: list[str], pattern: str | None,
                timeout: float) -> "VitestBatch":
    """One `vitest run --reporter=json` over `files`, or the whole suite with none, for the tests
    `-t pattern` selects, flattened to `{file, rel, name, status}` rows with each file's own status
    beside them (`VitestBatch.files`). `--bail=0` overrides a configured `bail`, which would
    report the tests it cut as skipped. The report is asked for in a
    temporary file, which keeps a vitest that writes it to the project by default from leaving an untracked file there; one
    that prints it instead is read from its output. Empty on any failure (no runner, a timeout, output that is not
    JSON), so every criterion then runs on its own. A red run still prints its JSON, so each
    assertion's and each file's own status is read. An error no test owns (vitest's "Unhandled
    Errors") fails a run that the report calls green, so the default reporter runs beside the
    JSON one to show it, and to show the banner a run that collects coverage prints. `green` says
    whether a green may be taken from the run: it exited 0, showed no unowned error and collected
    no coverage, which a line alone, covering less, could miss a threshold of."""
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "vitest.json"
        argv = _node_runner_argv(["vitest", "run", "--bail=0", "--reporter=default",
                                  "--reporter=json", f"--outputFile={report}", *files,
                                  *(["-t", pattern] if pattern else [])], repo_root)
        try:
            done = subprocess.run(argv, cwd=str(repo_root), capture_output=True, text=True,
                                  timeout=timeout, env=_verifier_env())  # nosec B603
            out = (report.read_text(encoding="utf-8")  # bare-read-ok: the runner's JSON report
                   if report.is_file() else done.stdout)
        except (OSError, UnicodeDecodeError, subprocess.TimeoutExpired) as exc:
            sdlc_md.debug("vitest_batch_cache", exc)  # advisory: fall back to the per-AC path
            return VitestBatch()
    start = out.find("{")
    try:
        data = json.loads(out[start:]) if start >= 0 else {}
    except ValueError:
        return VitestBatch()
    rows = VitestBatch()
    rows.files = {}
    here = Path(repo_root).resolve().as_posix() + "/"
    for result in data.get("testResults", []) if isinstance(data, dict) else []:
        file = str(result.get("name") or "").replace("\\", "/")
        rel = file.removeprefix(here)
        held = result.get("assertionResults", [])
        for a in held:
            row = {"file": file, "rel": rel, "name": a.get("fullName") or a.get("title") or "",
                   "status": a.get("status")}
            if a.get("ancestorTitles"):     # as `-t` reads the titles from vitest 5 on
                row["path"] = " > ".join([*a["ancestorTitles"], a.get("title") or ""])
            rows.append(row)
        if rows.files.get(rel) != "failed":      # one file may run in several projects
            rows.files[rel] = result.get("status")
    said = f"{done.stdout}\n{done.stderr}"
    rows.exit = done.returncode
    rows.covered = "Coverage enabled with" in said
    rows.clean = done.returncode == 0 and "Unhandled Errors" not in said
    rows.proven = set(rows.files) if rows.green else set()
    return rows


class VitestBatch(list):
    """The rows of one vitest run, with `resolved` counting the criteria answered from them.
    `files` holds each file's status, under its path from the root; `exit` is the run's exit code,
    `clean` False where it was not 0 or an error no test owns showed, `covered` True where it
    collected coverage, `proven` the files a green may be taken from (None for rows no run gave),
    and `names` the shared run's answers for name-only lines. `view()` gives each story its own
    count over the same rows, so workers never share one counter; the caller adds the views'
    counts."""

    resolved = 0
    files: dict = {}
    exit: int | None = None
    clean = True
    covered = False
    proven: set | None = None
    names: dict = {}

    def __init__(self, rows=()):
        super().__init__(rows)
        if isinstance(rows, VitestBatch):
            self.__dict__.update({k: v for k, v in rows.__dict__.items() if k != "resolved"})

    def __bool__(self) -> bool:      # a file that failed to load reports no row
        return bool(len(self) or self.files or self.names)

    @property
    def green(self) -> bool:
        return self.clean and not self.covered

    @property
    def repeatable(self) -> bool:
        """A run that exited red and collected no coverage: worth repeating without what failed."""
        return not self.covered and self.exit not in (None, 0)

    def failed_files(self) -> list[str]:
        return [rel for rel in self.files if self.files[rel] == "failed"
                or any(r["rel"] == rel and r["status"] == "failed" for r in self)]

    def view(self) -> "VitestBatch":
        return VitestBatch(self)


def _vitest_hits(rows: list[dict], file: str, name: str) -> list[dict]:
    return [r for r in rows if (r["file"] == file or r["file"].endswith("/" + file))
            and name in r["name"]]


def _node_line_alone(verifier: str, timeout: float, repo_root: Path) -> VerifierResult:
    """The run alone of a vitest or jest line whose red a batch gave, judged by each test's own
    status as the batch judged it: green only when every test the line selects ran and passed,
    and the run exited 0. The exit alone cannot say so, since both exit 0 past a test they
    skipped."""
    started = time.time()
    crit = vitest_criterion(verifier)
    if crit:
        run = _vitest_run(repo_root, [crit[0]], _js_regex_literal(crit[1]), timeout)
        rows = _vitest_hits(run, *crit)
        ok = run.exit == 0 and bool(rows) and all(r["status"] == "passed" for r in rows)
    else:
        pattern = verifier.strip().partition(" ")[2].strip().strip("\"'")
        rows, code, _covered = _jest_run(repo_root, timeout, pattern)
        ok = code == 0 and getattr(resolve_jest_from_cache(verifier, rows), "ok", False)
    return VerifierResult(ok, "vitest" if crit else "jest", 0 if ok else 1, "", "",
                          int((time.time() - started) * 1000))


def resolve_vitest_from_cache(verifier: str, rows: list[dict],
                              allow_shell: bool = True) -> VerifierResult | None:
    """The verdict the batch gives a name-only vitest line (`VitestBatch.names`, see
    `_vitest_shared`), a one-file, one-name vitest line or a `shell` line that runs one
    whole file, or None where the caller must run it alone: the line is none of these, no test of
    that file holds the name, or every test that does was skipped or left todo. A failed
    assertion is red, and so is a whole file that failed, to load or otherwise; a pass needs at
    least one assertion that passed, and a skip is never read as one. A named line whose file
    failed with no failed assertion runs alone, and so does every green of a file that is not
    `proven`, and a name the runner's version decides (one that spans a `describe` and its test). A `shell` line is answered only
    where shell lines may run (`allow_shell`), because the cache must not stand in for a run
    the trust boundary would refuse."""
    from lib import story_reach  # noqa: PLC0415 - it reads this module's line parsers
    if (name := vitest_name(verifier)) is not None:
        ok = getattr(rows, "names", {}).get(name)
        if ok is None:
            return None
        return VerifierResult(ok, "vitest", 0 if ok else 1, "",
                              "" if ok else f"batched vitest run: {name!r} failed", 0)
    crit = vitest_criterion(verifier)
    whole = None if crit else story_reach.whole_file(verifier)
    if crit is None and whole is None:
        return None
    if not allow_shell and verifier.strip().partition(" ")[0].lower() == "shell":
        return None
    statuses = getattr(rows, "files", {})
    if crit:
        hits = _vitest_hits(rows, *crit)
        # vitest 3 and 4 match `-t` against titles joined by a space, vitest 5 by ` > `: a name
        # that one joining holds and the other does not is left to the line's own run.
        if any((crit[1] in r["name"]) != (crit[1] in r.get("path", r["name"]))
               for r in rows if r["file"] == crit[0] or r["file"].endswith("/" + crit[0])):
            return None
        red = any(r["status"] == "failed" for r in hits)
        here = {r["file"] for r in hits}
        unsure = any(status == "failed" and any(f == rel or f.endswith("/" + rel) for f in here)
                     and not any(r["status"] == "failed" for r in rows if r["file"].endswith(rel))
                     for rel, status in statuses.items())
        what = repr(crit[1])
    else:       # vitest selects every file whose path holds the filter
        ran = [rel for rel in statuses if whole.lower() in rel.lower()]
        hits = [r for r in rows if any(r["file"] == rel or r["file"].endswith("/" + rel) for rel in ran)]
        red = any(statuses[rel] == "failed" for rel in ran) or any(r["status"] == "failed" for r in hits)
        unsure, what, needs = False, whole, set(ran)
    if red:
        return VerifierResult(False, "vitest", 1, "", f"batched vitest run: {what} failed", 0)
    proven = getattr(rows, "proven", None)
    if crit:
        needs = {r.get("rel") for r in hits}
    if (not unsure and (proven is None or needs <= proven)
            and any(r["status"] == "passed" for r in hits)):
        return VerifierResult(True, "vitest", 0, "", "", 0)
    return None


def _read_body(path: Path | str) -> str:
    """An artefact body, defaulted to empty when the file is unreadable or not valid UTF-8, so
    one wreck cannot abort a whole pass - and NAMED on stderr when that happens. A body that
    silently reads empty is indistinguishable from an artefact with no ACs in it, which is the
    difference between "nothing to prove" and "nothing was proved"."""
    p = Path(path)
    text = sdlc_md.read_text_safe(p)
    if not text and p.is_file() and p.stat().st_size:
        outside_text.tell(
            "warning: {p} is unreadable or not valid UTF-8 - read as an empty body",
            p=p,
            to=sys.stderr)
    return text


def is_external(text: str) -> bool:
    """Whether this artefact's `Provenance` field says its text came from outside the project.
    The one reader of that stamp, read by its first word, so `external (github #12)` counts
    (`sdlc_md.is_external`, which the field readers ask too)."""
    return sdlc_md.is_external(text)


def external_in(data: bytes) -> bool | None:
    """`is_external` asked of a file's bytes: True when it is stamped, False when it is not, and
    None when the bytes are not UTF-8 text, so that nobody can say. A stamp in a file with one bad
    byte, or in UTF-16, is still found."""
    if not re.search(rb"(?i)external|provenance", data.replace(b"\0", b"")):
        found = False
    else:
        texts = [data.decode("utf-8", "replace")]
        if b"\0" in data:
            texts += [data.decode(as_, "replace") for as_ in ("utf-16-le", "utf-16-be")]
            texts.append(data.replace(b"\0", b"").decode("utf-8", "replace"))
        # a line may end in any break Unicode knows, a lone carriage return among them
        found = any(is_external("\n".join(t.lstrip("\ufeff").splitlines())) for t in texts)
    if found:
        return True
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return None
    return None if b"\0" in data else False


def file_external(path: Path | str) -> bool | None:
    """`external_in` of the file at `path`; None too when it cannot be read. Every reader that
    asks whether a file is stamped asks here, and takes None for yes where a yes is the safe
    answer."""
    try:
        return external_in(Path(path).read_bytes())
    except OSError:
        return None


def _project_of(path: Path) -> Path | None:
    """The project an artefact's file belongs to: the folder that holds its `sdlc-studio/`."""
    for here in (Path(os.path.abspath(path)), Path(path).resolve()):    # as named, then its target
        for folder in here.parents:
            if folder.name == "sdlc-studio":
                return folder.parent
    return None


def shell_allowed_for(text: str, root: Path | str = ".", path: Path | None = None, *, allow_shell: bool = True,
                      allow_external: bool = False) -> bool:
    """May a `shell` verifier in THIS artefact's text be executed? Not without `allow_external`
    when the artefact is stamped external, or delivers a request that is, which is what makes a
    brief count it as outside text (`critic.external_provenance`). The request is looked for in the
    project at `root` and, given the artefact's `path`, in the project that file is in: a command
    may be given a story of another project than the one it is run from. A request that no file of
    either carries is counted as an outside one, since nobody can say where it came from.

    The technical control behind the documented trust boundary: externally ingested content
    must not reach a shell just because a workflow copied it into an artefact. This is the ONE
    definition - a second caller re-deriving it is how a lane runner came to execute a
    `shell` verifier on an external-provenance story that the authoritative runner refused,
    passing a criterion the project's own verifier failed.
    """
    if not allow_shell or allow_external:
        return allow_shell
    import critic  # noqa: PLC0415 - sibling; it reads what a unit delivers
    projects = {Path(root)} | ({_project_of(path)} - {None} if path else set())
    if is_external(text):
        return False
    asked = [critic.outside_requests(p, text) for p in sorted(projects)]
    return not (any(stamped for stamped, _gone in asked)
                or set.intersection(*(set(gone) for _stamped, gone in asked)))

def run_lines(verifiers: list[str], run, *, every: bool = False) -> list[tuple]:
    """Run a criterion's Verify lines in order through `run(line)`; `[(line, result), ...]`.

    The one loop every runner of a criterion goes through - `run`, the sprint lane runner and
    the revert check - so no two of them can disagree about which lines a criterion has. It
    stops at the first red line, which is all a verdict needs; `every` runs the rest too, for
    the revert check, which names each line that stays green without the change.
    """
    runs: list[tuple] = []
    for line in verifiers:
        result = run(line)
        runs.append((line, result))
        if not result.ok and not every:
            break
    return runs


def first_red(runs: list[tuple]) -> tuple:
    """A criterion's verdict from `run_lines`: its first red `(line, result)`, else its last."""
    return next((pair for pair in runs if not pair[1].ok), runs[-1])


#: The file each red criterion's own verifier output is appended to when set: one block per
#: failing criterion on a unit whose status claims completion, as the release gate reads that
#: claim. The scheduled corpus lane sets it, so a red it reports can be read in its own log.
RED_DETAIL_ENV = "SDLC_VERIFY_RED_DETAIL"
#: The per-verifier ceiling a runner sets from its own measured speed, which the release gate
#: reads too; `run` takes it when `--timeout` is not given.
VERIFY_TIMEOUT_ENV = "SDLC_VERIFY_TIMEOUT"
#: `run`'s per-verifier ceiling in seconds when neither `--timeout` nor the budget is set.
DEFAULT_TIMEOUT = 120


def _run_timeout(flag: int | None) -> int:
    """`run`'s per-verifier ceiling: `--timeout` when given, else `VERIFY_TIMEOUT_ENV` when it
    holds a positive integer, else `DEFAULT_TIMEOUT`."""
    if flag is not None:
        return flag
    try:
        budget = int(os.environ.get(VERIFY_TIMEOUT_ENV, ""))
    except ValueError:
        return DEFAULT_TIMEOUT
    return budget if budget > 0 else DEFAULT_TIMEOUT


#: The exit a batch's answer carries for a criterion over its per-verifier ceiling.
BATCH_TIMEOUT_EXIT = 124


def _record_red(story_path: Path, text: str, ac: str, verifier: str, result: VerifierResult,
                rerun=None, why: str = "") -> None:
    """Append criterion `ac`'s red to the file `RED_DETAIL_ENV` names: its `<record>::<AC>` id
    and `verifier`, the Verify line `result` is the run of, then that line's own exit, stdout
    and stderr under them. Of a criterion's several lines that is the red one, or the last when
    every line passed and the author's recorded verdict is the red.

    Nothing is written when the variable is unset, or when the unit's status claims no
    completion, which the release gate reads as unbuilt rather than red. A red a batch answered
    carries no output of its own, so `rerun` runs the verifier alone for the record, and the
    record names the batch's answer above it; the verdict stays the batch's. A batch's timeout
    (exit 124) is the exception: its own run would last a ceiling to record the same word, so
    the batch's answer is recorded as it is and the verifier is not run. A file that cannot
    be opened is named on stderr and the verdict stands. Each block is a
    single write to a file opened for appending, which keeps the gate's concurrent workers from
    splitting one another's blocks on a local filesystem."""
    dest = os.environ.get(RED_DETAIL_ENV)
    if not dest:
        return
    import gate  # noqa: PLC0415 - the release gate's own reading of a completion claim
    if not gate._claims_completion(sdlc_md.extract_field(text, "Status")):
        return
    if rerun is not None and result.exit_code != BATCH_TIMEOUT_EXIT:
        why = f"the batch answered: {result.stderr.strip()}; its own run, for this record:"
        result = rerun()
    rec = sdlc_md.extract_record_id(Path(story_path).stem) or Path(story_path).stem
    lines = [f"red: {rec}::{ac} - {verifier}", *([why] if why else []),
             f"exit {result.exit_code} after {result.duration_ms} ms"]
    for label, out in (("stdout", result.stdout), ("stderr", result.stderr)):
        if out.strip():
            lines += [f"--- {label}", out.rstrip()]
    try:
        fd = os.open(dest, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    except OSError as exc:
        outside_text.tell(
            "warning: {red_detail_env} names {dest}, which cannot be opened ({strerror}); "
            "{rec}::{ac}'s output is not recorded",
            red_detail_env=outside_text.trusted(RED_DETAIL_ENV, "word"),
            dest=dest,
            strerror=exc.strerror,
            rec=rec,
            ac=ac,
            to=sys.stderr)
        return
    try:
        os.write(fd, ("\n".join(lines) + "\n\n").encode("utf-8", "replace"))
    finally:
        os.close(fd)


def _timeout_under_load(result: VerifierResult, repo_root: Path) -> str | None:
    """The sentence naming load as the probable cause when `result` is a timeout (exit 124) and
    the host's one-minute load average is over the threshold, else None. The reading is
    `drive.load_probe`, the one probe `drive step` gates on, with its configured threshold; a
    failure that is not a timeout is never probed, and a probe that cannot run reads as no load."""
    if result.exit_code != BATCH_TIMEOUT_EXIT or "timeout" not in result.stderr:
        return None
    try:
        from lib import drive  # noqa: PLC0415 - read only when a timeout needs explaining
        got = drive.load_probe(repo_root)
    except Exception:  # noqa: BLE001 - an unreadable probe must not change a verdict
        return None
    if not got.get("over"):
        return None
    return (f"load is the probable cause: the one-minute load average is {got['load']:.2f}, "
            f"over the {got['threshold']} threshold")


def _small_change_code(repo_root: Path, text: str) -> dict[str, list[str]] | None:
    """The declared files' content for a unit that took the small-change path; None for any other
    unit, or where git cannot say, which its terminal transition reads as no recorded run."""
    if "**Small-change:**" not in text:
        return None
    import small_change  # noqa: PLC0415 - call time: it imports this module
    try:
        return small_change.code_state(repo_root, text)
    except (small_change.Refusal, OSError):
        return None


def verify_story(
    story_path: Path,
    dry_run: bool,
    timeout: int,
    repo_root: Path,
    jest_cache: list[dict] | None = None,
    pytest_cache: dict[str, bool] | None = None,
    pytest_collected: set[str] | None = None,
    allow_shell: bool = True,
    allow_external: bool = False,
    allow_fallback: bool = False,
    prior_fingerprints: dict[str, str] | None = None,
    vitest_cache: list[dict] | None = None,
    retry_red: bool | None = None,
    turns: Turns | None = None,
) -> StoryReport:
    """Run every AC verifier in one story and update its Verified state. With `jest_cache`
    (batch mode) a jest verifier resolves against the cached single run; anything not
    found there falls through to the authoritative per-AC subprocess.

    Shell-backed verifiers are executed only when `allow_shell` is set AND the story is not
    stamped `Provenance: external` (unless `allow_external` overrides) - the technical control
    matching the documented trust boundary, so externally ingested content cannot reach a
    shell just because a workflow copied it into a story.

    `retry_red` says which red lines are run again alone, on a longer timeout, before they
    count: True, every one that ran, batched or on its own (the release lane, for a story that
    claims completion); False, none; None, only one the pytest batch judged. `turns` is what a
    caller running several stories at once shares between them, so that a run again is alone.

    `prior_fingerprints` maps each criterion to the hash of the expression it last passed under
    (the previous report's `verifier_fingerprints`; a red run carries the last passing hash
    forward). A passing criterion whose expression hash is not among that set is a changed
    expression: when it was stamped `yes`, or downgraded to `no` by an earlier red run, it takes
    the run's date and loses its `Evidence:` bullet. Matching the set rather than the criterion
    id keeps a renumbered, unchanged criterion's stamp; with no prior entries nothing is
    restamped. A criterion edited to read exactly like another one is still a changed
    expression: the hash is in the set, but more criteria now hold it than before and this one
    did not hold it under its own id. A criterion that only lost a sharer of its expression is
    not restamped, since fewer criteria hold that hash than before. Two criteria that swap their
    expressions are not restamped either, a stated limit: every hash and every holder count is
    as it was, which reads exactly like two unchanged criteria renumbered."""
    prior_fingerprints = prior_fingerprints or {}
    prior_hashes = set(prior_fingerprints.values())
    text = _read_body(story_path)
    lines = _lines_as_written(text)
    blocks = criteria_blocks(text)
    prior_holders = collections.Counter(prior_fingerprints.values())
    current_holders = collections.Counter(
        verifier_fingerprint(b) for b in blocks if b.verifier is not None and not _is_manual(b.verifier))
    report = StoryReport(path=str(story_path), ac_count=len(blocks),
                         ac_fingerprint=ac_fingerprint(text),
                         code=_small_change_code(repo_root, text))
    story_allow_shell = shell_allowed_for(text, repo_root, story_path, allow_shell=allow_shell,
                                          allow_external=allow_external)
    pending: list = []  # (block, new_state) - applied bottom-up after the loop
    restamped: set[int] = set()  # heading lines whose evidence goes with the old stamp
    batched: set[str] = set()  # the verifier lines a batch answered, not their own run
    retried: list[dict] = []  # lines red in the batch and green alone, until a criterion owns them

    from lib import story_reach  # noqa: PLC0415 - it reads this module's line parsers
    turns = Turns() if turns is None else turns

    def run_alone(verifier: str) -> VerifierResult:
        with turns.beside():
            return run_verifier(verifier, timeout, repo_root,
                                allow_shell=story_allow_shell, allow_fallback=allow_fallback)

    counted: dict[str, object] = {}  # line -> the batch whose `resolved` counts it

    def run_one(verifier: str) -> VerifierResult:
        if refusal(text, verifier, repo_root, allow_shell=story_allow_shell,
                   allow_external=story_allow_shell):
            return run_alone(verifier)      # which refuses it: no batch may answer for it
        result = None
        if jest_cache is not None:
            result = resolve_jest_from_cache(verifier, jest_cache)
        if result is None and vitest_cache:
            result = resolve_vitest_from_cache(verifier, vitest_cache,
                                               allow_shell=story_allow_shell)
            if result is not None and isinstance(vitest_cache, VitestBatch):
                vitest_cache.resolved += 1
                counted[verifier] = vitest_cache
        parallel = False
        if result is None and pytest_cache is not None:
            result = resolve_pytest_from_cache(verifier, pytest_cache, pytest_collected)
            parallel = result is not None
            if parallel and isinstance(pytest_cache, PytestBatch):
                counted[verifier] = pytest_cache
        if result is None:
            result = run_alone(verifier)
        else:
            batched.add(verifier)
        wanted = parallel if retry_red is None else retry_red
        if wanted and not result.ok and result.kind != "blocked":
            # Red once: run it alone, on a longer timeout, before it counts. Green alone is a
            # flake under load, reported and not failed; red alone leaves the first verdict.
            longer = max(1, int(timeout * solo_retry_factor(repo_root)))
            with turns.alone():
                again = (_node_line_alone(verifier, longer, repo_root)
                         if verifier in batched and node_runner_words(verifier)
                         and vitest_name(verifier) is None and not story_reach.whole_file(verifier) else
                         run_verifier(verifier, longer, repo_root,
                                      allow_shell=story_allow_shell, allow_fallback=allow_fallback))
            if again.ok:
                batched.discard(verifier)
                if verifier in counted:     # it was answered by running alone
                    counted.pop(verifier).resolved -= 1
                retried.append({"verifier": verifier, **_load_reading(repo_root)})
                result = again
        return result

    for block in blocks:
        # Two distinct non-executable cases, counted SEPARATELY - conflating them is how a
        # deleted (rather than declared) verifier reaches a green release gate:
        #   * NO `Verify:` line at all -> UNSPECIFIED. An omission, not a claim. Nothing was
        #     asserted about this AC, so nothing was proved.
        #   * `Verify: manual ...` (or `manually ...`) -> MANUAL. A declared human-checked
        #     judgement call. Never shell it out (shelling prose timed out and reported
        #     "failed" instead - "manual" is honest, "failed" is not).
        if block.verifier is None:
            report.unspecified += 1
            continue
        if _is_manual(block.verifier):
            report.manual += 1
            continue

        # EVERY line runs, in order, and the first red one is the criterion's verdict and the
        # line its failure names. Once only the first ran, so a criterion that must hold
        # in two environments was green while its second line failed.
        runs = run_lines(block.verifiers, run_one)
        verifier, result = first_red(runs)
        times = {line: ms for line, ran in runs
                 if (ms := _run_millis(line, ran, line in batched, counted.get(line)))}
        if times:
            report.run_ms[block.ac_id] = times
        fingerprint = verifier_fingerprint(block)
        # A retried line is reported only when the criterion as a whole is green: another line
        # red alone, or the author's recorded verdict, leaves the criterion red and not flaky.
        flaked = [{"ac": block.ac_id, **found} for found in retried]
        retried.clear()

        if result.ok:
            recorded = (block.verified_state or "").strip().lower()
            # PROVENANCE, not just value. `update_verified` writes `no (<date>)` itself when a
            # stamped-green criterion goes red, so a bare `no` carrying no reason is very likely
            # this tool's own downgrade rather than anybody's disclosure - `git log -S` puts the
            # corpus's dated `no` lines in sprint-close commits. Treating those as sticky made the
            # red-fix-green loop impossible to close: the selector went green and the run still
            # refused, with hand-editing markdown the only way out. An author recording a real miss
            # states WHY, and that reason is what makes the verdict theirs.
            authored = _DOWNGRADE_NOTE not in block.verified_reason
            if recorded and recorded not in sdlc_md.VERIFIED_POSITIVE and authored:
                # The selector is green and the AUTHOR recorded that the criterion is not met, or
                # recorded something nobody can read. Before BG0733 this branch did not exist: the
                # run rewrote the line to `yes`, so an honest disclosure was destroyed by the very
                # command that read it. The author's verdict wins over the selector's, and the line
                # is left exactly as written - a derived verdict never overwrites a recorded one.
                report.failed += 1
                report.failures.append({
                    "ac": block.ac_id,
                    "verifier": block.verifier,
                    "kind": "recorded-not-verified",
                    "exit_code": 0,
                    "stderr": (f"the selector passed, but this criterion records "
                               f"`Verified: {block.verified_state}`"
                               + (f" - {block.verified_reason}" if block.verified_reason else "")),
                    "duration_ms": result.duration_ms,
                    "score": result.score,
                    "vacuous": result.vacuous,
                })
                _record_red(story_path, text, block.ac_id, verifier, result,
                            why=report.failures[-1]["stderr"])
                continue
            report.verified += 1
            report.passed.append(block.ac_id)
            report.flaky.extend(flaked)
            report.verifier_fingerprints[block.ac_id] = fingerprint
            borrowed = (prior_fingerprints.get(block.ac_id) != fingerprint
                        and current_holders[fingerprint] > prior_holders[fingerprint])
            expression_changed = bool(prior_hashes) and (fingerprint not in prior_hashes or borrowed)
            if recorded == "yes" and expression_changed:
                # The stamp attests to a run of an EARLIER expression. Re-dating it and dropping
                # that run's evidence makes it say what this run judged.
                report.flips.append({"ac": block.ac_id, "old_state": "yes", "new_state": "yes",
                                     "restamped": "verify expression changed"})
                report.changed += 1
                if not dry_run:
                    pending.append((block, "yes"))
                    restamped.add(block.heading_line)
            if block.verified_reason.strip():
                # Group 4 of the widened pattern is the whole reason the pattern was widened. It
                # used to be interpolated only into a failure message, so for a POSITIVE value -
                # `manual - confirmed independently by the reviewer` - it reached nothing at all.
                report.recorded_reasons.append(
                    {"ac": block.ac_id, "state": recorded, "reason": block.verified_reason.strip()})
            # Flip when nothing is recorded, and ALSO when what is recorded is this tool's own
            # downgrade now cleared by a green selector - otherwise the line stays `no` forever and
            # the red-fix-green loop still cannot close, just one branch further along.
            if not recorded or recorded not in sdlc_md.VERIFIED_POSITIVE:
                # `old_state` is the audit field for exactly this event. Hardcoding "none" made a
                # cleared verdict indistinguishable from one that was never there, which removed
                # the last trace of what the run overwrote.
                report.flips.append({"ac": block.ac_id,
                                    "old_state": recorded or "none", "new_state": "yes"})
                report.changed += 1
                if not dry_run:
                    pending.append((block, "yes"))
                    if expression_changed:
                        restamped.add(block.heading_line)
        else:
            if block.ac_id in prior_fingerprints:
                # A red run keeps the last passing hash, so a later pass can still tell that
                # the evidence on file belongs to an older expression.
                report.verifier_fingerprints[block.ac_id] = prior_fingerprints[block.ac_id]
            report.failed += 1
            loaded = _timeout_under_load(result, repo_root)
            report.failures.append(
                {
                    "ac": block.ac_id,
                    "verifier": verifier,     # the red line, not necessarily the first
                    "kind": result.kind,
                    "exit_code": result.exit_code,
                    "status": "timeout-under-load" if loaded else "fail",
                    **({"probable_cause": loaded} if loaded else {}),
                    "stderr": result.stderr.strip()[:500],
                    "duration_ms": result.duration_ms,
                    "score": result.score,
                    "vacuous": result.vacuous,
                    "partly_skipped": result.partly_skipped,
                }
            )
            _record_red(story_path, text, block.ac_id, verifier, result,
                        rerun=(lambda v=verifier: run_alone(v)) if verifier in batched else None)
            if result.vacuous:
                report.vacuous += 1
            if result.partly_skipped:
                report.partly_skipped += 1
            if block.verified_state == "yes":
                report.stale += 1
                report.flips.append({"ac": block.ac_id, "old_state": "yes", "new_state": "no"})
                report.changed += 1
                if not dry_run:
                    # The downgrade records what it replaced, as a flip's `old_state` does: the
                    # author's reason on the positive verdict is carried after the mark, never
                    # dropped. The mark stays first, so the next green run still reads the line
                    # as this tool's own and clears it.
                    was = block.verified_reason.strip()
                    pending.append((block, f"no ({sdlc_md.now_date()}) - {_DOWNGRADE_NOTE}"
                                           + (f"; was: {was}" if was else "")))

    # Apply write-backs BOTTOM-UP: an insertion shifts every line below it, so
    # applying top-down from one parse compounds a one-line drift per prior
    # insert (the Given/Verified/When misordering in the field). Reverse order
    # leaves every earlier block's cached indices valid.
    for block, state in sorted(pending, key=lambda bs: bs[0].heading_line, reverse=True):
        lines = update_verified(lines, block, state)
        if block.heading_line in restamped:
            lines = drop_evidence(lines, block)

    if report.changed and not dry_run:
        new_text = _joined(lines)
        if not text.endswith("\n"):
            new_text = new_text.removesuffix("\n")
        sdlc_md.atomic_write(story_path, new_text)

    return report


#: The unit types whose acceptance criteria this module EXECUTES. A story and a bug are both
#: DELIVERY units: each is planned, sized, gated by the criteria floor and reaches a terminal
#: status by being built, so a criterion on either has something to gate. A CR or an RFC is a
#: REQUEST - it is decomposed rather than delivered, so an executable check on one would gate
#: nothing, and `file_finding.check_prose_acs` still refuses to write it. The split is the
#: repo's own delivery/discovery vocabulary rather than a list invented here.
VERIFIABLE_PREFIXES = ("US", "BG")

#: Where each verifiable prefix's files live, relative to the workspace.
_UNIT_DIRS = {"US": "stories", "BG": "bugs"}


def unit_dirs(repo_root: Path, stories_dir: Path) -> list[Path]:
    """Every directory holding a verifiable unit, given the `--dir` the caller named.

    `--dir` names the stories directory (its historical meaning, kept so no caller breaks).
    The bugs directory is its sibling, derived rather than configured: a bug that cannot be
    found is a bug whose criteria cannot run, which is the defect this resolves."""
    out = [stories_dir]
    if stories_dir.name == "stories":
        bugs = stories_dir.parent / "bugs"
        if bugs.exists():
            out.append(bugs)
    return out


def walk_units(dirs: Iterable[Path], prefixes: tuple[str, ...] = VERIFIABLE_PREFIXES) -> list[Path]:
    """Every verifiable unit file across `dirs`, sorted within each directory."""
    out: list[Path] = []
    for d in dirs:
        out.extend(walk_stories(d, prefixes))
    return out


def walk_stories(stories_dir: Path,
                 prefixes: tuple[str, ...] = ("US",)) -> Iterable[Path]:
    """Yield every unit file in a directory, sorted, EXCLUDING companion docs. Matches the
    shared `sdlc_md.iter_artifact_files` discipline: a file counts only when its stem resolves
    to a record id with one of `prefixes` and it does not carry a declared companion suffix (a
    `US0001-login-consultations.md` note must not be verified - executing its quoted example
    `Verify:` lines runs arbitrary shell from a non-story document). Case-insensitive.

    `prefixes` defaults to stories alone so every existing caller is unchanged; the callers
    that verify a whole batch pass `VERIFIABLE_PREFIXES` and reach bugs too."""
    if not stories_dir.exists():
        return []
    from lib import conventions
    # stories_dir is normally <root>/sdlc-studio/stories; the config read falls back to the
    # default suffix set if the shape differs, so this is safe either way.
    repo_root = stories_dir.parent.parent if stories_dir.name == "stories" else stories_dir
    suffixes = tuple(f"-{s}" for s in conventions.companion_suffixes(repo_root))
    out = []
    for p in sorted(stories_dir.glob("*.md")):
        if not p.is_file() or p.name == "_index.md":
            continue
        if suffixes and p.stem.endswith(suffixes):
            continue  # a companion/note under a shared id, not the story itself
        rec = sdlc_md.extract_record_id(p.stem) or ""
        if sdlc_md.norm_id(rec).startswith(tuple(prefixes)):
            out.append(p)
    return out


def write_report(path: Path, stories: list[StoryReport], dry_run: bool = False,
                 merge: bool = True) -> None:
    """Write the per-story verification summary to JSON.

    by default this MERGES the run's stories into any existing report (this run's
    entries win, others are preserved), so verifying a sprint one story at a time accumulates
    and the Done-gate finds every verified story. `merge=False` rebuilds the report from this
    run only (the `--fresh` path). In dry-run the snapshot enumerates the pending `flips`
    (ac, old_state, new_state) so the preview's most actionable output is recoverable.
    """
    stamp = sdlc_md.now_iso8601()
    new_stories = {
        os.path.basename(s.path).replace(".md", ""): {
            "ac_count": s.ac_count,
            "verified": s.verified,
            "failed": s.failed,
            "partly_skipped": s.partly_skipped,
            "stale": s.stale,
            "manual": s.manual,
            "unspecified": s.unspecified,
            "passed": s.passed,
            "failures": s.failures,
            "flips": s.flips,
            "recorded_reasons": s.recorded_reasons,
            # when THIS story was verified, so the Done gate can tell a fresh green from a
            # stale one carried forward by the merge.
            "verified_at": stamp,
            # what was verified: a hash of the ACs and their verifiers. The Done gate
            # prefers this over mtime, so metadata-only edits do not invalidate a green.
            "ac_fingerprint": s.ac_fingerprint,
            # a unit on the small-change path only: the declared files' content it ran against
            **({"code": s.code} if s.code is not None else {}),
            # what each line that ran took, held against the line so an edited one reads as
            # untimed; the entry is replaced whole, so a re-run drops the older times
            **({"run_ms": s.run_ms} if s.run_ms else {}),
            # per criterion, the expression it last passed under: the next run compares it
            # to the current one to see that a pass is under a changed expression
            "verifier_fingerprints": s.verifier_fingerprints,
        }
        for s in stories
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    # Locked read-merge-write, written atomically: parallel verifiers of different stories
    # each merge into the report the previous one wrote, so no entry is lost.
    with _report_lock(path):
        merged = new_stories
        if merge and path.exists():
            try:
                prior = json.loads(path.read_text(  # bare-read-ok: not an artefact body; the
                        # enclosing except already catches UnicodeDecodeError via ValueError
                        encoding="utf-8")).get("stories", {})
                if isinstance(prior, dict):
                    merged = {**prior, **new_stories}  # this run's entries take precedence
            except (ValueError, OSError):
                pass
        data = {
            "generated_at": sdlc_md.now_iso8601(),
            "dry_run": dry_run,
            "stories": merged,
        }
        sdlc_md.atomic_write(path, json.dumps(data, indent=2))


@contextlib.contextmanager
def _report_lock(path: Path):
    """An exclusive lock on a sibling `.lock` file for the report's read-merge-write. A no-op
    where `flock` is unavailable (Windows)."""
    try:
        import fcntl
    except ImportError:
        yield
        return
    with open(path.with_name(path.name + ".lock"), "w", encoding="utf-8") as fh:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)


def append_history(path: Path, stories: list[StoryReport], dry_run: bool) -> None:
    """Append one JSONL line per story per run, so the gate has an audit trail.

    Answers "when did AC-3 last pass / regress" that a single overwriting
    snapshot cannot. Append-only.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    at = sdlc_md.now_iso8601()
    with path.open("a", encoding="utf-8") as fh:
        for s in stories:
            fh.write(json.dumps({
                "at": at,
                "dry_run": dry_run,
                "story": os.path.basename(s.path).replace(".md", ""),
                "verified": s.verified,
                "failed": s.failed,
                "stale": s.stale,
                "passed": s.passed,
                "failed_acs": [f["ac"] for f in s.failures],
                "exit": 1 if s.failed else 0,
            }) + "\n")
    sdlc_md.roll_jsonl(path)  # bound the append-only history so it cannot grow without limit


# -----------------------------------------------------------------------------
# CLI
# -----------------------------------------------------------------------------


# The project-root resolver lives in `lib.sdlc_md` - ONE implementation the whole family shares.
# These names stay here because `repo_map.py`, `lessons.py` and `loop_guard.py` already import
# them from this module; they are aliases to the shared functions, never a second copy. A copy
# would drift, and a drifted resolver is how a writer and its reader stop agreeing where a file
# lives - the defect this resolver exists to prevent.
under_root = sdlc_md.under_root
discover_root = sdlc_md.discover_root
resolve_root = sdlc_md.resolve_root
_ROOT_MARKERS = sdlc_md.ROOT_MARKERS


def worklist_ids(path: Path | str) -> list[str]:
    """The artifact ids a worklist/tranche file names, in file order, de-duplicated.

    Deliberately the SAME tolerances as the sprint planner's tranche reader - markdown
    bullets are stripped, a `#` comment or heading line is skipped, a repeated id is one
    member - so one file can drive both and neither reads a batch the other cannot.
    """
    out: list[str] = []
    # An unreadable worklist RAISES rather than degrading to an empty batch: the caller named
    # this file, and reading it as empty would silently narrow the batch it approved.
    text = Path(path).read_text(encoding="utf-8")  # bare-read-ok: an operator-named batch
    # source, not an artefact body - a silent empty read would narrow the approved batch
    for line in text.splitlines():
        line = line.strip().lstrip("-*").strip()
        if not line or line.startswith("#"):
            continue
        m = sdlc_md.ID_SEARCH_RE.search(line)
        if m:
            out.append(sdlc_md.norm_id(m.group(0)))
    return list(dict.fromkeys(out))


def scope_flag(args: argparse.Namespace) -> str:
    """The batch-scope flag the caller passed, or "" for a whole-workspace run.

    `--story`/`--id` are NOT scopes in this sense: they name one story and predate the
    batch forms, which is why they are excluded here and left exactly as they were.
    """
    if getattr(args, "ids", None):
        return "--ids"
    if getattr(args, "worklist", None):
        return "--worklist"
    if getattr(args, "from_run", False):
        return "--from-run"
    return ""


def _scope_ids(args: argparse.Namespace, repo_root: Path) -> tuple[list[str], str | None]:
    """(normalised ids the scope names, refusal). The refusal is a message, not an
    exception, so the caller returns exit 2 having written nothing."""
    flag = scope_flag(args)
    if flag == "--ids":
        wanted: list[str] = []
        for chunk in args.ids:
            wanted += [tok for tok in re.split(r"[,\s]+", chunk) if tok]
        return list(dict.fromkeys(sdlc_md.norm_id(w) for w in wanted)), None
    if flag == "--worklist":
        p = under_root(repo_root, args.worklist)
        if not p.is_file():
            return [], f"no worklist file at {p}"
        return worklist_ids(p), None
    if not run_state.is_open(repo_root):
        return [], ("no run is open, so --from-run has no approved batch to scope to. Open "
                    "one (`sprint plan --write`), or name the batch with --ids/--worklist")
    return list(dict.fromkeys(
        sdlc_md.norm_id(b) for b in (run_state.read(repo_root).get("batch") or []))), None


def _scoped_paths(args: argparse.Namespace, repo_root: Path) -> tuple[list[Path], str | None]:
    """Resolve a scope to story files under `--dir`, or a refusal message.

    An id resolving to nothing REFUSES: a silent skip is read by the completion gate as
    "that unit had nothing to fail". A batch source that legitimately carries non-delivery
    ids (`--worklist`, `--from-run` carry CRs and RFCs) has those dropped and SAID so; ids
    typed by hand into `--ids` are taken literally.

    Stories AND bugs resolve. A lane's return rule - verify your unit before returning - was
    unrunnable for every bug in a batch while this walked stories alone, so a bug lane could
    only return BLOCKED or claim a verification it had not performed.
    """
    flag = scope_flag(args)
    ids, refusal = _scope_ids(args, repo_root)
    if refusal:
        return [], refusal
    if flag != "--ids":
        units = [i for i in ids if i.startswith(VERIFIABLE_PREFIXES)]
        skipped = len(ids) - len(units)
        if skipped:
            outside_text.tell(
                "{flag}: {skipped} non-delivery id(s) skipped - `run` verifies {value}",
                flag=flag,
                skipped=skipped,
                value=outside_text.trusted('/'.join(VERIFIABLE_PREFIXES), "word"),
                to=sys.stderr)
        ids = units
    by_id: dict[str, Path] = {}
    for p in walk_units(unit_dirs(repo_root, under_root(repo_root, args.dir))):
        by_id.setdefault(sdlc_md.norm_id(sdlc_md.extract_record_id(p.stem) or ""), p)
    missing = [i for i in ids if i not in by_id]
    if missing:
        return [], (f"{flag} names {len(missing)} id(s) with no unit file under "
                    f"{args.dir} or its sibling bugs/: {', '.join(missing)}")
    if not ids:
        return [], (f"{flag} resolved to no units - refusing to fall back to a "
                    f"whole-workspace run, which is the cost a scope exists to avoid")
    return [by_id[i] for i in ids], None



# --- Line coverage of a unit's OWN added lines by its OWN verifiers -------------------------
#
# Every surviving mutant the seats found in RUN-01M1WPNV sat on a branch the unit's own
# selectors never executed. The plan-time mutant table cannot name branches that do not exist
# yet, and the done-gate reads only those rows. This measures the thing directly: run the unit's
# own pytest selectors under `coverage`, following the child interpreters they spawn, and list
# every line the unit itself added that nothing executed.

COVERAGE_FLOOR = (7, 10)          # `patch = subprocess` shipped in 7.10
COVERAGE_ABSENT = "coverage: not measured - the coverage module is absent"
COVERAGE_NO_BASE = "coverage: not measured - no base ref"
_TRACED_VERBS = {"pytest"}
_REFS_LINE_RE = re.compile(r"(?im)^\s*Refs:\s*(.+)$")


class CoverageUnavailable(RuntimeError):
    """The interpreter that runs the selectors cannot measure coverage: the module is absent
    or below the floor. Refused, never read as `uncovered: 0`."""


def coverage_interpreter() -> str:
    """The interpreter the selectors run under for measurement: `SDLC_COVERAGE_PYTHON` when
    set, else this one. Named so a test can point it at a wrapper that hides the module."""
    return os.environ.get("SDLC_COVERAGE_PYTHON") or sys.executable


def coverage_version(python: str) -> tuple | None:
    """`coverage.__version__` on `python` as a tuple, or None when the import fails THERE."""
    try:
        cp = subprocess.run([python, "-c", "import coverage; print(coverage.__version__)"],
                            capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    if cp.returncode != 0:
        return None
    nums = re.findall(r"\d+", cp.stdout.strip())
    return tuple(int(n) for n in nums[:3]) if nums else None


def _unit_commit_shas(root: Path, base: str, unit: str) -> set:
    """Commits in `base..HEAD` whose SUBJECT names the unit id, or whose `Refs:` line(s) do -
    one id per line as the commit-msg hook writes them, or the older comma-separated single
    line. Parsed from the message text: git's trailer parser does not see a `Refs:` line that
    sits above the sign-off block. A commit naming the unit only in body prose is not its
    commit."""
    want = sdlc_md.norm_id(unit)
    cp = subprocess.run(["git", "-C", str(root), "log", "--format=%H%x00%s%x00%B%x00",
                         f"{base}..HEAD"], capture_output=True, text=True, timeout=120,
                        env=_git_env())
    if cp.returncode != 0:
        raise CoverageUnavailable(outside_text.own(
                "git could not list {base}..HEAD: {value}",
                base=base,
                value=(cp.stderr or '').strip().splitlines()[:1]))
    shas: set = set()
    said = iter(cp.stdout.split("\0"))      # git keeps no NUL in a message
    for sha, subject, body in zip(said, said, said):
        ids = {sdlc_md.norm_id(i) for i in re.findall(r"\b(?:US|BG|CR|RFC)-?\d{4,}\b", subject)}
        for m in _REFS_LINE_RE.finditer(body):
            ids |= {sdlc_md.norm_id(i) for i in re.findall(r"\b(?:US|BG|CR|RFC)-?\d{4,}\b", m.group(1))}
        if want in ids:
            shas.add(sha.strip())
    return shas


def _unit_added_lines(root: Path, rel: str, unit_shas: set) -> set:
    """Line numbers of `rel` (working copy) that the unit added: blamed to one of the unit's
    commits, or uncommitted. `git blame` follows the lines to where they sit NOW, so an earlier
    commit's additions are counted at their current numbers."""
    cp = subprocess.run(["git", "-C", str(root), "blame", "--porcelain", "--", rel],
                        capture_output=True, text=True, timeout=120, env=_git_env())
    if cp.returncode != 0:
        # blame cannot see a file HEAD does not hold. An UNTRACKED file the unit wrote is
        # wholly uncommitted, so every line is the unit's; read as "no lines" it was invisible,
        # and a new module with a dead function measured as zero statements, all covered.
        path = root / rel
        if path.is_file() and _untracked(root, rel):
            return set(range(1, len(sdlc_md.read_text_safe(path).splitlines()) + 1))
        return set()
    out: set = set()
    for line in cp.stdout.splitlines():
        m = re.match(r"^([0-9a-f]{40}) \d+ (\d+)(?: \d+)?$", line)
        if not m:
            continue
        sha, final = m.group(1), int(m.group(2))
        if sha == "0" * 40 or sha in unit_shas:
            out.add(final)
    return out


def _untracked(root: Path, rel: str) -> bool:
    cp = subprocess.run(["git", "-C", str(root), "ls-files", "--error-unmatch", "--", rel],
                        capture_output=True, text=True, timeout=60, env=_git_env())
    return cp.returncode != 0


def _affects_hash(root: Path, rels: list) -> str:
    h = hashlib.sha256()
    for rel in sorted(rels):
        p = root / rel
        h.update(rel.encode()); h.update(b"\0")
        h.update(p.read_bytes() if p.is_file() else b"<absent>"); h.update(b"\0")
    return h.hexdigest()


def coverage_report(root, unit_path: Path, unit: str, *, base_ref: str | None = None,
                    timeout: int = 900, allow_shell: bool = True,
                    allow_external: bool = False) -> dict:
    """Which of the unit's own added lines did its own verifiers execute?

    Returns `{"ok", "base_ref", "affects_hash", "files": {rel: {"status", "added", "uncovered",
    "executed"}}, "untraced": [...], "uncovered_total", "errors": [...]}`. `status` is
    `measured`, `not measurable` (not Python) or `not measured` (a Python file whose selectors
    are all untraced verbs). Raises CoverageUnavailable when the measurement cannot be taken.
    """
    root = Path(root)
    text = sdlc_md.read_text_safe(unit_path)
    uid = sdlc_md.norm_id(unit)
    base = str(base_ref or run_state.unit_base_ref(root, uid) or "").strip()
    if not base:
        raise CoverageUnavailable(
            outside_text.own(
                    "{coverage_no_base}: no run's approved batch names {uid}, and no `--base "
                    "<ref>` was given - the ref belongs to the unit's run, and this check must "
                    "not invent one",
                    coverage_no_base=outside_text.trusted(COVERAGE_NO_BASE, "word"),
                    uid=uid))
    if not _ref_exists(root, base):
        raise CoverageUnavailable(outside_text.own(
                "coverage: not measured - base ref `{base}` does not resolve here",
                base=base))
    if not _is_ancestor(root, base):
        # a ref off the line of history has no commits "since" it: the measurement would read
        # zero added lines and pass, which is the gate satisfied by a wrong ref
        raise CoverageUnavailable(outside_text.own(
                "coverage: not measured - base ref `{base}` is not an ancestor of HEAD, so "
                "nothing since it can be attributed",
                base=base))
    python = coverage_interpreter()
    version = coverage_version(python)
    if version is None:
        raise CoverageUnavailable(outside_text.own(
                "{coverage_absent} on {python} - install it (pip install 'coverage>=7.10') or "
                "set review.line_coverage: off",
                coverage_absent=outside_text.trusted(COVERAGE_ABSENT, "word"),
                python=python))
    if version < COVERAGE_FLOOR:
        raise CoverageUnavailable(outside_text.own(
                "coverage: not measured - coverage {value} on {python} is below the floor "
                "{value2} that subprocess patching needs",
                value='.'.join(map(str, version)),
                python=python,
                value2=outside_text.trusted('.'.join(map(str, COVERAGE_FLOOR)), "word")))
    selectors, untraced = [], []
    for block in criteria_blocks(text):
        expr = (block.verifier or "").strip()
        if not expr or _is_manual(expr):
            continue
        try:
            kind, argv = _build_command(expr, cwd=root, globs=False)
        except ValueError:
            untraced.append(expr); continue
        if kind in _TRACED_VERBS and isinstance(argv, list) and not refusal(
                text, expr, root, unit_path, allow_shell=allow_shell,
                allow_external=allow_external):
            selectors.append(argv[1:])
        else:
            untraced.append(expr)
    affects = [r.strip().strip("`") for r in sdlc_md.affects_files(text)]
    files: dict = {}
    for rel in affects:
        files[rel] = {"status": "measured" if rel.endswith(".py") else "not measurable",
                      "added": [], "uncovered": [], "executed": 0}
    unit_shas = _unit_commit_shas(root, base, uid)
    executed_by_file: dict = {}
    py_targets = [r for r in affects if r.endswith(".py")]
    if selectors and py_targets:
        data_dir = root / "sdlc-studio" / ".local" / "coverage"
        data_dir.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="sdlc-cov-") as tmp:
            rc = Path(tmp) / "coveragerc"
            data_file = data_dir / f"{uid}.coverage"
            rc.write_text("[run]\nparallel = True\npatch = subprocess\nbranch = False\n"
                          f"data_file = {data_file}\n"
                          "source = " + ",".join(sorted({str((root / r).parent) for r in py_targets})) + "\n",
                          encoding="utf-8")
            for stale in data_dir.glob(f"{uid}.coverage*"):
                stale.unlink()
            env = {**_verifier_env(), "COVERAGE_RCFILE": str(rc)}

            def run_cov(argv: list, *, must_succeed: bool = False) -> None:
                # A run cut short by the timeout has written a partial data file; left behind,
                # the next run would combine it and read a dead line as executed. Purge, then
                # refuse by name - nothing is read from a measurement that did not finish. A
                # verifier's own exit code is its verdict, not this lane's; coverage's own
                # verbs (combine, json) failing is a measurement that never happened, and read
                # as "no data" it was zero added statements everywhere, at exit 0.
                try:
                    cp = subprocess.run(argv, cwd=str(root), capture_output=True, text=True,
                                        timeout=timeout, env=env)
                    if must_succeed and cp.returncode != 0:
                        raise CoverageUnavailable(
                            outside_text.own(
                                    "coverage: not measured - `{value}` exited {returncode} on "
                                    "{python}: {value2}",
                                    value=' '.join(map(str, argv[-4:-2])),
                                    returncode=cp.returncode,
                                    python=python,
                                    value2=(cp.stderr or cp.stdout).strip().splitlines()[-1:]))
                except subprocess.TimeoutExpired as exc:
                    for stale in data_dir.glob(f"{uid}.coverage*"):
                        stale.unlink()
                    raise CoverageUnavailable(
                        outside_text.own(
                                "coverage: not measured - `{value}` exceeded {timeout}s under "
                                "coverage, and a run cut short is not evidence",
                                value=' '.join(map(str, exc.cmd[-2:])),
                                timeout=timeout)) from exc

            for argv in selectors:
                run_cov([python, "-m", "coverage", "run", "-m", "pytest", "-q", "-p",
                         "no:cacheprovider", *argv])
            run_cov([python, "-m", "coverage", "combine", "-q", "--keep"], must_succeed=True)
            out_json = Path(tmp) / "cov.json"
            run_cov([python, "-m", "coverage", "json", "-q", "-o", str(out_json)], must_succeed=True)
            try:
                data = json.loads(out_json.read_text(encoding="utf-8")).get("files", {})  # bare-read-ok: coverage's own JSON in a temp dir, not an artefact; unreadable is refused beside it
            except (OSError, ValueError) as exc:
                raise CoverageUnavailable(outside_text.own(
                        "coverage: not measured - coverage's JSON report could not be read on "
                        "{python}: {exc}",
                        python=python,
                        exc=exc)) from exc
            for path, info in data.items():
                rel_key = os.path.relpath(path, root) if os.path.isabs(path) else path
                executed_by_file[rel_key] = (set(info.get("executed_lines", [])),
                                             set(info.get("missing_lines", [])))
            for stale in data_dir.glob(f"{uid}.coverage*"):
                stale.unlink()
    uncovered_total = 0
    for rel, entry in files.items():
        if entry["status"] != "measured":
            continue
        if not selectors:
            entry["status"] = "not measured - no traced verifier"; continue
        added = _unit_added_lines(root, rel, unit_shas)
        executed, missing = executed_by_file.get(rel, (set(), set()))
        statements = {ln for ln in added if ln in executed or ln in missing}
        unc = sorted(ln for ln in statements if ln not in executed)
        entry["added"] = sorted(statements); entry["uncovered"] = unc
        entry["executed"] = len(statements) - len(unc)
        uncovered_total += len(unc)
    return {"ok": uncovered_total == 0, "unit": uid, "base_ref": base,
            "affects_hash": _affects_hash(root, affects), "files": files,
            "untraced": untraced, "uncovered_total": uncovered_total,
            "interpreter": python, "coverage_version": ".".join(map(str, version))}


def print_coverage(rep: dict) -> None:
    for rel, entry in rep["files"].items():
        if entry["status"] == "measured":
            outside_text.tell(
                "coverage: {rel}: {count} added statement(s), {executed} executed, {count2} "
                "uncovered{value}",
                rel=rel,
                count=len(entry['added']),
                executed=entry['executed'],
                count2=len(entry['uncovered']),
                value=": " + ", ".join(map(str, entry["uncovered"])) if entry["uncovered"] else "")
        else:
            outside_text.tell("coverage: {rel}: {status}", rel=rel, status=entry['status'])
    for expr in rep["untraced"]:
        outside_text.tell("coverage: not traced - `{expr}` contributes no coverage", expr=expr)
    outside_text.tell(
        "coverage: uncovered: {uncovered_total} (base {value}, coverage {coverage_version} on "
        "{interpreter})",
        uncovered_total=rep['uncovered_total'],
        value=rep['base_ref'][:12],
        coverage_version=rep['coverage_version'],
        interpreter=rep['interpreter'])



# --- Coverage rulings: a line ruled equivalent, INSIDE the artefact ------------------------
#
# A ruling lives in a `## Coverage Rulings` table in the unit's own file - tracked, never in
# `.local/` - keyed on file, line and the file's content hash, the rule the mutation ledger
# applies to its rows: a ruling about bytes the file no longer has counts for nothing.

COVERAGE_RULINGS_HEADING = "## Coverage Rulings"
_RULINGS_HEADER = ("| File | Line | Hash | Reason | Author | Date |\n"
                   "| --- | --- | --- | --- | --- | --- |\n")
#: The reason and author cells accept a BACKSLASH-ESCAPED pipe, because a reason naming code
#: often carries one and the writer escapes it; `_uncell` puts it back. Without this the writer
#: reported success and the parser read no row at all - a waiver counted by nothing.
_RULING_ROW_RE = re.compile(r"^\|\s*(?P<file>[^|]+?)\s*\|\s*(?P<line>\d+)\s*\|\s*(?P<hash>[0-9a-f]{12,64})\s*\|"
                            r"\s*(?P<reason>(?:[^|\\]|\\.)*?)\s*\|\s*(?P<author>(?:[^|\\]|\\.)*?)\s*\|"
                            r"\s*(?P<date>[^|]*?)\s*\|\s*$")


def _uncell(value: str) -> str:
    """A markdown cell's escaped pipe, read back as the character the author wrote."""
    return (value or "").replace("\\|", "|")


def coverage_rulings(text: str) -> list:
    """Every ruling row the artefact carries: `[{file, line, hash, reason, author, date}]`."""
    m = re.search(r"(?ms)^## Coverage Rulings\s*\n(.*?)(?=^## |\Z)", text)
    if not m:
        return []
    out = []
    for line in m.group(1).splitlines():
        r = _RULING_ROW_RE.match(line.strip())
        # A WITHDRAWN row stays in the table - the withdrawal is the audit trail - and counts
        # for nothing from here on.
        if (r and r.group("file").lower() != "file" and not r.group("file").startswith("-")
                and not r.group("reason").strip().lower().startswith("withdrawn ")):
            out.append({"file": r.group("file"), "line": int(r.group("line")), "hash": r.group("hash"),
                        "reason": _uncell(r.group("reason")), "author": _uncell(r.group("author")),
                        "date": r.group("date")})
    return out


def _file_hash(root: Path, rel: str) -> str:
    p = Path(root) / rel
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else ""


def live_rulings(root, text: str) -> tuple:
    """`(live, stale)`: a ruling is live while the file still has the bytes it was made on."""
    live, stale = [], []
    for r in coverage_rulings(text):
        (live if _file_hash(root, r["file"]).startswith(r["hash"]) else stale).append(r)
    return live, stale


#: The shortest reason a coverage ruling or its withdrawal may carry. "typo" or "unreachable"
#: names nothing a reader can check; the length is a floor on effort, not on honesty, and it is
#: deliberately low because the real control is that the ruling is PUBLISHED in the artefact.
COVERAGE_REASON_MIN = 20


def add_coverage_ruling(root, unit_path: Path, rel: str, line: int, reason: str,
                        author: str = "sdlc-studio") -> dict:
    """Write one ruling into the artefact, refusing a reason below `COVERAGE_REASON_MIN`."""
    floor = COVERAGE_REASON_MIN
    if len((reason or "").strip()) < floor:
        raise ValueError(outside_text.own(
                "coverage rule refused: a reason of {count} character(s) is below the floor of "
                "{floor} - a ruling is not a free bypass of the gate",
                count=len((reason or '').strip()),
                floor=floor))
    if " ".join(str(reason).split()).lower().startswith("withdrawn "):
        # `withdrawn ` opens the cell a withdrawal writes, and `coverage_rulings` reads a row
        # starting with it as retracted - so a reason that happens to open with the word would
        # be written, reported ruled, and counted by nothing
        raise ValueError(outside_text.own(
                "coverage rule refused: a reason may not begin with `withdrawn`, which is how a "
                "withdrawal marks a row - reword it, or the ruling is written and read by nothing"))
    root = Path(root)
    digest = _file_hash(root, rel)
    if not digest:
        raise ValueError(outside_text.own(
                "coverage rule refused: {rel} is not a readable file under the root",
                rel=rel))
    for r in coverage_rulings(text if (text := sdlc_md.read_text_safe(unit_path)) else ""):
        if r["file"] == rel and int(r["line"]) == int(line) and r["hash"] == digest[:len(r["hash"])]:
            raise ValueError(outside_text.own(
                    "coverage rule refused: {rel}:{line} already carries a live ruling on these "
                    "bytes - a second row for one line double-counts it in the report's live "
                    "rulings and says nothing the first does not",
                    rel=rel,
                    line=line))
    text = sdlc_md.read_text_safe(unit_path)
    # A markdown cell cannot hold a raw `|` or a newline: interpolated, the first splits the row
    # into more cells than the header has and the second splits it across two lines, and the row
    # the reader writes is then one the parser cannot read - reported as success, counted by
    # nothing. Escape the pipe and fold the whitespace, so what is written is what is read back.
    reason_cell = " ".join(str(reason).split()).replace("|", "\\|")
    author_cell = " ".join(str(author).split()).replace("|", "\\|") or "sdlc-studio"
    row = f"| {rel} | {int(line)} | {digest[:16]} | {reason_cell} | {author_cell} | {sdlc_md.now_iso8601()[:10]} |\n"
    if COVERAGE_RULINGS_HEADING in text:
        m = re.search(r"(?ms)^## Coverage Rulings\s*\n.*?(?=^## |\Z)", text)
        block = text[m.start():m.end()].rstrip("\n") + "\n" + row + "\n"
        text = text[:m.start()] + block + text[m.end():]
    else:
        # before the Revision History when there is one, so the table sits with the evidence
        m = re.search(r"(?m)^## Revision History", text)
        insert = f"{COVERAGE_RULINGS_HEADING}\n\n{_RULINGS_HEADER}{row}\n"
        text = (text[:m.start()] + insert + text[m.start():]) if m else (text.rstrip("\n") + "\n\n" + insert)
    sdlc_md.atomic_write(unit_path, text)
    return {"file": rel, "line": int(line), "hash": digest[:16]}


def apply_rulings(root, text: str, rep: dict) -> dict:
    """Subtract the live rulings from a coverage report's uncovered lines; name the stale."""
    live, stale = live_rulings(root, text)
    ruled = {(r["file"], r["line"]) for r in live}
    total = 0
    for rel, entry in rep.get("files", {}).items():
        if entry.get("status") != "measured":
            continue
        entry["ruled"] = [ln for ln in entry.get("uncovered", []) if (rel, ln) in ruled]
        entry["uncovered"] = [ln for ln in entry.get("uncovered", []) if (rel, ln) not in ruled]
        total += len(entry["uncovered"])
    rep["uncovered_total"] = total
    rep["ok"] = total == 0
    rep["rulings"] = {"live": len(live), "stale": [f"{r['file']}:{r['line']}" for r in stale]}
    return rep


def withdraw_coverage_ruling(root, unit_path: Path, rel: str, line: int, reason: str,
                             author: str = "sdlc-studio") -> dict:
    """Mark one ruling WITHDRAWN in place, on the record, with a reason.

    The row is not deleted: a table that quietly loses a row cannot be audited, and the reason
    a waiver was withdrawn is the part a reviewer reads. `coverage_rulings` skips a withdrawn
    row, so it counts for nothing afterwards - live or stale.
    """
    floor = COVERAGE_REASON_MIN
    if len((reason or "").strip()) < floor:
        raise ValueError(outside_text.own(
                "coverage withdraw refused: a reason of {count} character(s) is below the floor "
                "of {floor} - a withdrawal is recorded, never silent",
                count=len((reason or '').strip()),
                floor=floor))
    text = sdlc_md.read_text_safe(unit_path)
    said = " ".join(str(reason).split()).replace("|", "\\|")
    out, hit = [], False
    for row in text.splitlines(True):
        m = _RULING_ROW_RE.match(row.strip())
        # matched on the ROW's own identity, never on its reason text: rulings written in one
        # pass share a reason, and a text match withdrew whichever row came first rather than
        # the one named - a withdrawal that silently retracts somebody else's waiver
        if (not hit and m and m.group("file") == rel and int(m.group("line")) == int(line)
                and not _uncell(m.group("reason")).strip().lower().startswith("withdrawn ")):
            row = (f"| {m.group('file')} | {m.group('line')} | {m.group('hash')} "
                   f"| withdrawn {sdlc_md.now_iso8601()[:10]}: {said} "
                   f"(was: {m.group('reason')}) | {m.group('author')} | {m.group('date')} |\n")
            hit = True
        out.append(row)
    if not hit:
        raise ValueError(outside_text.own(
                "coverage withdraw refused: no live ruling names {rel}:{line} - a withdrawal "
                "that matches nothing has done nothing",
                rel=rel,
                line=line))
    sdlc_md.atomic_write(unit_path, "".join(out))
    return {"file": rel, "line": int(line), "withdrawn": True}


def cmd_coverage(args: argparse.Namespace) -> int:
    root = resolve_root(args)
    fields = {"file": args.file, "line": args.line, "reason": args.reason,
              "author": getattr(args, "author", None)}
    if getattr(args, "fields_file", None):
        # THE RECOMMENDED PATH for the reason: prose read off disk (or stdin with `-`) never
        # crosses a shell, so a backtick or a `$(` in it is stored, not executed. A flag given
        # beside the document overrides it, as the sibling writers do.
        import file_finding as _ff  # noqa: PLC0415 - the one shared loader
        try:
            doc = _ff.load_fields_file(args.fields_file, allowed=("file", "line", "reason", "author"))
        except ValueError as exc:
            outside_text.refused("verify_ac", f"coverage rule refused: {exc}", to=sys.stderr)
            return 2
        for key, val in doc.items():
            if fields.get(key) is None:
                fields[key] = val
    missing = [k for k in ("file", "line", "reason") if fields.get(k) in (None, "")]
    if missing:
        outside_text.tell(
            "coverage rule refused: missing {v1} - give each as a flag or in the "
            "--fields-file document",
            v1=outside_text.trusted(', '.join(missing), "word"),
            to=sys.stderr)
        return 2
    found = sdlc_md.find_by_id(root, args.id)
    if not found:
        outside_text.tell(
            "coverage rule refused: no artefact with id {v1}",
            v1=args.id,
            to=sys.stderr)
        return 2
    writer = withdraw_coverage_ruling if args.action == "withdraw" else add_coverage_ruling
    try:
        res = writer(root, found[0], str(fields["file"]), int(fields["line"]),
                     str(fields["reason"]), author=fields.get("author") or "sdlc-studio")
    except ValueError as exc:
        outside_text.refused("verify_ac", str(exc), to=sys.stderr)
        return 2
    if res.get("withdrawn"):
        outside_text.tell(
            "coverage withdraw: {value} {file}:{line} WITHDRAWN - the row stays in the table "
            "with its reason, and counts for nothing from here",
            value=sdlc_md.norm_id(args.id),
            file=res['file'],
            line=res['line'])
        return 0
    outside_text.tell(
        "coverage rule: {value} {file}:{line} ruled equivalent on hash {hash} - subtracted from "
        "uncovered in the coverage report, void when the file's bytes change",
        value=sdlc_md.norm_id(args.id),
        file=res['file'],
        line=res['line'],
        hash=res['hash'])
    return 0


def _prior_fingerprints(path: Path) -> dict[str, dict[str, str]]:
    """Each story's per-criterion expression hashes from the live report; empty when the report
    is absent or unreadable, so a first run restamps nothing."""
    try:
        stories = json.loads(path.read_text(  # bare-read-ok: the live verify report JSON, not
                encoding="utf-8")).get("stories", {})  # an artefact body; the guard covers it
    except (OSError, ValueError):
        return {}
    if not isinstance(stories, dict):
        return {}
    return {name: entry["verifier_fingerprints"] for name, entry in stories.items()
            if isinstance(entry, dict) and isinstance(entry.get("verifier_fingerprints"), dict)}


def cmd_run(args: argparse.Namespace) -> int:
    """Run verifiers across stories, update files, and write the report."""
    repo_root = resolve_root(args)
    args.timeout = _run_timeout(args.timeout)

    flag = scope_flag(args)
    # `--story` / `--id` narrow the run exactly as the newer scopes do, so they carry exactly the
    # same hazard: a rebuild from a narrowed set deletes every verdict outside it. Excluding them
    # left the data loss this refusal exists to prevent one flag away - measured: a whole-workspace
    # report holding four stories, then `run --id US0001 --fresh`, exit 0, three verdicts gone
    # including a FAILING one, so the completion gate saw no failure record.
    narrowing = flag or ("--id" if getattr(args, "id", None)
                         else "--story" if getattr(args, "story", None) else "")
    if narrowing and getattr(args, "fresh", False):
        flag = narrowing
        # A rebuild keeps only THIS run's entries. Scoped, that silently deletes every
        # verdict outside the scope - including the freshness fields the completion gate
        # reads - and the loss is invisible until a gate reports a green story unverified.
        # Refused before any work, so the report on disk is byte-identical afterwards.
        outside_text.tell(
            "error: --fresh with {flag} would rebuild the report from the scope alone, "
            "discarding every verdict outside it. Drop the scope to rebuild the whole "
            "report, or drop --fresh so the scoped run merges into it.",
            flag=outside_text.trusted(flag, "word"),
            to=sys.stderr)
        return 2

    if flag:
        paths, refusal = _scoped_paths(args, repo_root)
        if refusal:
            outside_text.refused("verify_ac", f"error: {refusal}", to=sys.stderr)
            return 2
    elif args.story:
        paths = [Path(args.story)]
        if not paths[0].exists():
            # The natural first invocation passes a story ID here (the flag is named
            # --story, its sibling commands take --id): an id-shaped value that is not
            # a real path resolves as an id before erroring. A value that is neither
            # is an ERROR (exit 2) naming BOTH failed lookups, never a silent skip -
            # a typo'd --story read as "all ACs green" to a gate.
            rec = sdlc_md.extract_record_id(args.story)
            if rec and args.story == rec:
                target = sdlc_md.norm_id(rec)
                matches = [p for p in walk_stories(under_root(repo_root, args.dir))
                           if sdlc_md.norm_id(sdlc_md.extract_record_id(p.stem) or "") == target]
                if matches:
                    paths = matches[:1]
                else:
                    outside_text.tell(
                        "no story file at {v1}, and no story with that id under {v2}",
                        v1=args.story,
                        v2=outside_text.trusted(args.dir, "given"),
                        to=sys.stderr)
                    return 2
            else:
                outside_text.tell("no story file at {v1}", v1=args.story, to=sys.stderr)
                return 2
    elif getattr(args, "id", None):  # resolve --id US/BGNNNN under --dir (case-insensitive)
        target = sdlc_md.norm_id(args.id)
        matches = [p for p in walk_units(unit_dirs(repo_root, under_root(repo_root, args.dir)))
                   if sdlc_md.norm_id(sdlc_md.extract_record_id(p.stem) or "") == target]
        if not matches:
            outside_text.tell(
                "no unit file for id {v1} under {v2} or its sibling bugs/",
                v1=args.id,
                v2=outside_text.trusted(args.dir, "given"),
                to=sys.stderr)
            return 2
        paths = matches[:1]
    else:
        paths = list(walk_stories(under_root(repo_root, args.dir)))

    if not paths:
        outside_text.tell("no stories found", to=sys.stderr)
        return 2

    # with --batch, run jest once and resolve jest verifiers from the cached assertions
    # instead of a cold `jest -t` start per AC (a field sprint measured ~48 cold starts / 70s).
    batch_on = getattr(args, "batch", False)
    jest_cache = jest_batch_cache(repo_root, args.timeout) if batch_on else None
    allowed = {"allow_shell": not args.no_shell, "allow_external": args.allow_external}
    pytest_cache = (pytest_batch_cache(repo_root, args.timeout, pytest_verifier_files(paths, **allowed))
                    if batch_on else None)
    pytest_collected = pytest_batch_collected(pytest_cache) if pytest_cache else None
    if pytest_cache is not None:
        outside_text.tell(
            "batch: cached {count} pytest node(s) from one run{value}",
            count=len(pytest_cache),
            value=outside_text.own(" - {reason}", reason=pytest_cache.reason) if pytest_cache.reason else "",
            to=sys.stderr)
    if getattr(args, "batch", False):
        outside_text.tell(
            "batch: cached {count} jest assertion(s) from one run",
            count=len(jest_cache),
            to=sys.stderr)
    vitest_targets = vitest_batch_targets(paths, **allowed) if batch_on else []
    vitest_cache = (vitest_batch_cache(repo_root, list(dict.fromkeys(f for f, _ in vitest_targets)),
                                       args.timeout) if vitest_targets else None)
    if vitest_cache is not None:
        shared = len(vitest_cache.names)
        outside_text.tell(
            "batch: cached {count} vitest assertion(s) from one run{value}",
            count=len(vitest_cache),
            value=outside_text.own(", and {shared} name-only answer(s) from the shared run", shared=shared) if shared else "",
            to=sys.stderr)

    reports: list[StoryReport] = []
    overall_fail = 0
    overall_pass = 0
    prior_report = _prior_fingerprints(under_root(repo_root, args.report))
    for p in paths:
        if not p.exists():
            outside_text.tell("skip: {p} not found", p=p, to=sys.stderr)
            continue
        report = verify_story(
            p, args.dry_run, args.timeout, repo_root, jest_cache=jest_cache,
            prior_fingerprints=prior_report.get(p.stem),
            pytest_cache=pytest_cache, pytest_collected=pytest_collected,
            vitest_cache=vitest_cache,
            allow_shell=not getattr(args, "no_shell", False),
            allow_external=getattr(args, "allow_external", False),
            allow_fallback=getattr(args, "allow_shell_fallback", False),
        )
        reports.append(report)
        overall_fail += report.failed
        overall_pass += report.verified
        tag = "DRY" if args.dry_run else "APL"
        outside_text.tell(
            "[{tag}] {name}: ac={ac_count} pass={verified} fail={failed} "
            "partly_skipped={partly_skipped} manual={manual} unspecified={unspecified} "
            "changes={changed}",
            tag=tag,
            name=p.name,
            ac_count=report.ac_count,
            verified=report.verified,
            failed=report.failed,
            partly_skipped=report.partly_skipped,
            manual=report.manual,
            unspecified=report.unspecified,
            changed=report.changed)
        for fail in report.failures:
            outside_text.tell(
                "        FAIL {ac}: {verifier}",
                ac=fail['ac'],
                verifier=fail['verifier'])
            if fail.get("probable_cause"):
                outside_text.tell(
                    "          cause: {probable_cause}",
                    probable_cause=fail['probable_cause'])
            if fail["stderr"]:
                stderr_lines = fail["stderr"].splitlines()
                for line in stderr_lines[:3]:
                    print(f"          | {line}")
            for hint in _not_found_hints(fail, repo_root):
                outside_text.tell("          hint: {hint}", hint=hint)

    # Write the report in dry-run too (to a distinct path, so the live report is
    # not clobbered) and append the run to the history log.
    report_path = under_root(repo_root, args.report)
    if args.dry_run:
        report_path = report_path.with_name(report_path.stem + ".dry-run" + report_path.suffix)
    write_report(report_path, reports, dry_run=args.dry_run, merge=not getattr(args, "fresh", False))
    append_history(repo_root / "sdlc-studio" / ".local" / "verify-history.jsonl", reports, args.dry_run)
    partly = [f"{sdlc_md.extract_record_id(Path(r.path).stem) or Path(r.path).stem} {f['ac']}"
              for r in reports for f in r.failures if f.get("partly_skipped")]
    # Over one artefact with no partial skip the total repeats its story line's counts, so it is
    # printed only when it adds something and a clean single-artefact success stays two lines.
    if len(reports) > 1 or partly:
        print(_total_line(
            sum(r.verified for r in reports), overall_fail, sum(r.manual for r in reports),
            sum(r.unspecified for r in reports), partly))
    if outside_text.held():    # the lines above name files, so they are in fences
        outside_text.tell(
            "wrote {report_path}: {verified} passed, {failed} failed, {manual} manual, "
            "{unspecified} unspecified", report_path=outside_text.trusted(report_path, "place"),
            verified=overall_pass, failed=overall_fail, manual=sum(r.manual for r in reports),
            unspecified=sum(r.unspecified for r in reports))
    else:
        outside_text.tell("wrote {report_path}", report_path=report_path)

    # A UNIT THIS COMMAND COULD NOT READ IS NOT A UNIT THAT PASSED. Three states are refused,
    # and they are refused separately because they have different fixes:
    #   * a criteria section that parses to NOTHING - the writer and this parser disagree about
    #     a claim somebody did make. 75 bug files are in this state today.
    #   * criteria that parse but carry NO verifier at all - `ac=N pass=0 unspecified=N`, which
    #     is 36 files today and is where widening the parser MOVES the unreadable ones. Without
    #     this arm the fix converts a would-be refusal into a silent exit 0 while the count
    #     improves: the defect reproduced in a different costume. Named by a seat at plan review.
    #   * no criteria section at all - REPORTED, not refused. 232 files, most of them filed
    #     findings that never claimed a verifier, and nothing else in the tree refuses them.
    # Before this, every one of them printed a line byte-comparable to a clean pass and exited 0.
    # Which units carried a SECTION is read from the files, because the report does not carry
    # it - and the distinction is the whole of AC2. A unit with no section never claimed a
    # verifier; one whose section parses to nothing made a claim this parser cannot read.
    had_section = {str(q) for q in paths
                   if "## Acceptance Criteria" in sdlc_md.read_text_safe(q)}
    unreadable = [r for r in reports if r.ac_count == 0 and str(r.path) in had_section]
    vacuous = [r for r in reports
               if r.ac_count and not (r.verified or r.failed or r.manual)]
    for r in unreadable:
        outside_text.refused("verify_ac", f"REFUSED {Path(r.path).name}: it carries a `## Acceptance Criteria` section and this command "
              f"parsed NO criteria from it, so it executed nothing. Accepted shapes are a "
              f"`### ACn: title` heading or a `- [ ] **ACn** ...` bullet, each with a "
              f"`- **Verify:** <command>` line in bold.", to=sys.stderr)
    for r in vacuous:
        outside_text.refused("verify_ac", f"REFUSED {Path(r.path).name}: {r.ac_count} criterion/criteria parsed and NONE carries a "
              f"`Verify:` line, so nothing was executed. An omitted verifier is not a passed "
              f"one - declare `- **Verify:** manual <what a human checks>` if that is the "
              f"truth.", to=sys.stderr)
    if unreadable or vacuous:
        return 2

    if getattr(args, "coverage", False):
        cov_rc = 0
        cov_entries: dict = {}
        for p in paths:
            uid = sdlc_md.extract_record_id(p.stem) or p.stem
            try:
                rep = coverage_report(repo_root, p, uid, base_ref=getattr(args, "base", None),
                                      timeout=max(int(args.timeout), 900),
                                      allow_shell=not args.no_shell,
                                      allow_external=args.allow_external)
            except CoverageUnavailable as exc:
                outside_text.refused("verify_ac", str(exc), to=sys.stderr)
                return 2
            print_coverage(rep)
            cov_entries[os.path.basename(str(p)).replace(".md", "")] = rep
            if rep["uncovered_total"]:
                cov_rc = 1
        try:
            # the SAME file the run just wrote - the dry-run path when dry-running - so a gate
            # reading the report finds the coverage beside the verdicts it belongs to
            data = sdlc_md.read_json(report_path, None) or {}
            data.setdefault("coverage", {}).update(cov_entries)
            sdlc_md.atomic_write(report_path, json.dumps(data, indent=2) + "\n")
        except (OSError, ValueError, AttributeError) as exc:
            outside_text.tell("coverage: report not written: {exc}", exc=exc, to=sys.stderr)
        if cov_rc:
            return cov_rc
    return 1 if overall_fail > 0 else 0


def corpus_scan(repo_root, kind: str = "bugs") -> dict:
    """The three blind states across a whole artefact class, counted by SHIPPED code.

    Ships rather than living in a throwaway script, so the before and after figures of any fix
    are produced by the same routine. Kept as three counts rather than one total: they are
    different defects with different fixes, and a single number hides the vacuous state inside
    an improving trend.
    """
    root = Path(repo_root) / "sdlc-studio" / kind
    out = {"files": 0, "no_section": 0, "unreadable": 0, "no_verifier": 0, "ok": 0}
    for f in sorted(root.glob("*.md")):
        if f.name.startswith("_"):
            continue
        out["files"] += 1
        text = sdlc_md.read_text_safe(f)
        if "## Acceptance Criteria" not in text:
            out["no_section"] += 1
            continue
        blocks = criteria_blocks(text)
        if not blocks:
            out["unreadable"] += 1
        elif not any(b.verifier for b in blocks):
            out["no_verifier"] += 1
        else:
            out["ok"] += 1
    return out


def cmd_corpus_scan(args: argparse.Namespace) -> int:
    res = corpus_scan(resolve_root(args), args.kind)
    outside_text.tell(
        "corpus scan ({kind}): {files} file(s) - {ok} readable and verifier-bearing, "
        "{unreadable} with a section this parser cannot read, {no_verifier} parsed but carrying "
        "no verifier, {no_section} with no criteria section at all",
        kind=outside_text.trusted(args.kind, "given"),
        files=res['files'],
        ok=res['ok'],
        unreadable=res['unreadable'],
        no_verifier=res['no_verifier'],
        no_section=res['no_section'])
    return 0


_PASS_TOKENS = {"pass", "passing", "passed", "done", "verified", "covered", "green"}

# The section heading, used only to tell a BROKEN matrix from an unwritten one. The table
# itself is found structurally (`_matrix_header`), never by this - a matrix under a differently
# worded heading still counts.
_MATRIX_HEADING_RE = re.compile(r"(?im)^\s{0,3}#{1,6}\s*AC Coverage Matrix\b")


def _row_story_id(cell: str) -> str:
    """The normalised story id in a matrix Story cell (bare `US0001` or a `[US0001](..)`
    link), or "" if none - the matching key for the story-qualified cross-check."""
    m = re.search(r"[A-Za-z]{1,5}-?\d+", cell or "")
    return sdlc_md.norm_id(m.group(0)) if m else ""


def _report_failed_acs(report_path: Path | str) -> set[str]:
    """ACs the latest verify-report marks failing, keyed `STORYID::AC` (both upper-cased),
    for the matrix cross-check. Story-qualifying the key stops one story's failing AC1 from
    flagging every other story's AC1 in a merged report. Missing/unreadable report
    -> empty set (cross-check is then skipped)."""
    p = Path(report_path)
    if not p.exists():
        return set()
    try:
        data = json.loads(p.read_text(  # bare-read-ok: not an artefact body; the enclosing
                # except already catches UnicodeDecodeError via ValueError
                encoding="utf-8"))
    except (ValueError, OSError):
        return set()
    failed = set()
    stories = data.get("stories", {})
    # dict: keyed by story stem; list: each entry carries its own `path`.
    items = (stories.items() if isinstance(stories, dict)
             else [(st.get("path", ""), st) for st in stories])
    for key, st in items:
        stem = Path(str(key)).stem if key else ""
        sid = sdlc_md.norm_id(sdlc_md.extract_record_id(stem) or stem) if stem else ""
        for f in st.get("failures", []):  # each failure carries the failing AC id
            ac = str(f.get("ac", "")).upper()
            failed.add(f"{sid}::{ac}" if sid else ac)
    return failed


# A pytest node id in a Test Cases cell: a `.py` file, then `::` and the names inside it. A
# parametrisation suffix (`[case-1]`) is left off, since it names a case, not a definition. A
# dotted name is read whole, since `file.py::module.name` is pytest's doctest form.
_NODE_ID_RE = re.compile(
    r"(?<![\w./-])((?:[\w.-]+/)*[\w.-]*\w\.py)((?:::[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*)+)")
# Directories never searched for a named test file: tool caches and dependency trees.
_TREE_SKIP = {".git", "node_modules", "__pycache__", ".venv", "venv", ".tox", ".mypy_cache",
              ".pytest_cache", ".ruff_cache"}


class _TestTree:
    """The project's own Python files, for resolving the node ids a test-spec matrix names.

    A node id whose file part holds a `/` is looked up at that path from the root, wherever it
    leads, or failing that as the end of a longer path among the walked files; a bare file name
    matches any walked file of that name. The walk skips tool caches, dependency trees and
    nested checkouts (a directory holding its own `.git`, such as a worktree), so what only
    they define resolves through its explicit path alone. The walk is made once, and only when
    a name needs it.
    """

    def __init__(self, root: Path) -> None:
        self.root = Path(root)
        self._by_name: dict[str, list[Path]] | None = None
        self._parsed: dict[Path, tuple] = {}   # each file read and parsed once per check

    def _index(self) -> dict[str, list[Path]]:
        if self._by_name is None:
            self._by_name = {}
            for top, dirs, files in os.walk(self.root):
                dirs[:] = sorted(d for d in dirs if d not in _TREE_SKIP
                                 and not os.path.exists(os.path.join(top, d, ".git")))
                for f in files:
                    if f.endswith(".py"):
                        self._by_name.setdefault(f, []).append(Path(top) / f)
        return self._by_name

    def files(self, name: str) -> list[Path]:
        """The files a node id's file part names."""
        name = name[2:] if name.startswith("./") else name
        if "/" in name and (self.root / name).is_file():
            return [self.root / name]
        tail = "/" + name
        return [f for f in self._index().get(Path(name).name, [])
                if "/" not in name or f.as_posix().endswith(tail)]

    def unresolved(self, cell: str) -> list[tuple[str, str]]:
        """`(node id, why)` for each node id in `cell` that nothing in the tree defines.

        pytest's doctest form, `file.py::module.name` or a module's own `file.py::module`, names
        a docstring rather than a test definition, so it resolves when a file it names holds that
        doctest; a name that is no such doctest is resolved as a test."""
        out = []
        for m in _NODE_ID_RE.finditer(cell or ""):
            found = self.files(m.group(1))
            if not found:
                out.append((m.group(0), f"no file {m.group(1)} in the tree"))
                continue
            names = m.group(2).split("::")[1:]
            if len(names) == 1 and any(_doctest_defined(self._parse(f), names[0]) for f in found):
                continue
            whys = [_names_defined(self._parse(f), names) for f in found]
            if all(whys):
                more = f" (nor in the {len(whys) - 1} other file(s) so named)" if len(whys) > 1 else ""
                out.append((m.group(0), whys[0] + more))
        return out

    def _parse(self, path: Path) -> tuple:
        """`(display path, module or None, classes by name, why unreadable)` for `path`."""
        if path not in self._parsed:
            try:
                rel = path.relative_to(self.root).as_posix()
            except ValueError:
                rel = path.as_posix()
            text = sdlc_md.read_text_safe(path)
            module, why = None, ""
            if not text and path.is_file() and path.stat().st_size:
                why = f"{rel} is not readable as UTF-8"
            else:
                try:
                    module = ast.parse(text)
                except (SyntaxError, ValueError):
                    why = f"{rel} does not parse as Python"
            classes = ({n.name: n for n in ast.walk(module) if isinstance(n, ast.ClassDef)}
                       if module else {})
            self._parsed[path] = (rel, module, classes, why)
        return self._parsed[path]


#: A binding whose value this check does not read, such as what an assignment binds: like a base
#: class defined elsewhere, a doctest it might hold is not reported.
_UNREAD = object()


def _doctest_defined(parsed: tuple, name: str) -> bool:
    """True when `name` has the form of a doctest id pytest's `--doctest-modules` gives, and the
    parsed file holds that doctest.

    The name opens with a module name: the file's stem, or for an `__init__.py` its package's
    directory, alone or after the last one or more of the directories above it on its path
    from the root. pytest's import modes name a module in these forms, which one depending on
    the packages around the file and the rootdir; that choice is not read here, so any of them
    resolves. After it comes the qualified name of the class, function or method whose
    docstring holds an example `doctest.DocTestParser` finds, or nothing for the module's own
    docstring; a prompt holding only a comment or nothing is no example. pytest looks for
    doctests on what the module binds when it has run, its classes and what they bind, never
    inside a function, so each name is looked up as `_bindings` reads it."""
    rel, module = parsed[0], parsed[1]
    if module is None:
        return False
    path = Path(rel)
    owner = list(path.parent.parts) + ([] if path.stem == "__init__" else [path.stem])
    parts = name.split(".")
    for k in range(1, min(len(parts), len(owner)) + 1):
        if parts[:k] == owner[-k:] and any(_holds_example(node)
                                           for node in _bindings(module, parts[k:])):
            return True
    return False


def _holds_example(node) -> bool:
    """True when `node`'s docstring holds an example pytest collects, or the binding is unread."""
    if node is _UNREAD:
        return True
    try:
        return bool(doctest.DocTestParser().get_examples(ast.get_docstring(node, clean=False) or ""))
    except ValueError:  # pytest's collection of the file fails on the same docstring
        return False


def _bindings(scope, quals: list[str]) -> list:
    """What the qualified name `quals` may be bound to once `scope` (a module) has run: each a
    class or function definition, or `_UNREAD`. A name is looked up in the module's body and
    then in each class it may be."""
    found = [scope]
    for qual in quals:
        found = [b for node in found
                 for b in ([_UNREAD] if node is _UNREAD else
                           _bound_after(node.body, qual, []) if isinstance(node, (ast.Module, ast.ClassDef))
                           else [])]
    return found


def _bound_after(body: list, name: str, bound: list) -> list:
    """What `name` may be bound to after the statements `body` run, from `bound` before them.

    A def or class statement binds the name to what `_decorated` reads it as, and a later one
    rebinds it, so the last wins. An import or `del` leaves it holding no doctest of this
    module's own, and an assignment binds it to `_UNREAD`. Under an `if`, either branch may
    run, and with no `else` the binding before it may stand; under a `with`, its body does;
    under a loop, a `try` or a `match`, any block may run or none, and a `finally` block always
    runs after them. Where it depends on which ran, every definition that may be bound counts."""
    for stmt in body:
        if isinstance(stmt, _TEST_DEFS):
            bound = _decorated(stmt, bound) if stmt.name == name else bound
        elif isinstance(stmt, (ast.Import, ast.ImportFrom)):
            bound = [] if any((a.asname or a.name.split(".")[0]) == name
                              for a in stmt.names) else bound
        elif isinstance(stmt, (ast.Assign, ast.AnnAssign, ast.Delete)):
            targets = stmt.targets if not isinstance(stmt, ast.AnnAssign) else (
                [stmt.target] if stmt.value is not None else [])
            if any(isinstance(n, ast.Name) and n.id == name and isinstance(n.ctx, (ast.Store, ast.Del))
                   for t in targets for n in ast.walk(t)):
                bound = [] if isinstance(stmt, ast.Delete) else [_UNREAD]
        elif isinstance(stmt, ast.If):
            bound = _bound_after(stmt.body, name, bound) + _bound_after(stmt.orelse, name, bound)
        elif isinstance(stmt, (ast.With, ast.AsyncWith)):
            bound = _bound_after(stmt.body, name, bound)
        else:
            blocks = ([getattr(stmt, "body", []), getattr(stmt, "orelse", [])]
                      + [h.body for h in getattr(stmt, "handlers", []) + getattr(stmt, "cases", [])])
            for block in blocks:
                bound = bound + _bound_after(block, name, bound)
            bound = _bound_after(getattr(stmt, "finalbody", []), name, bound)
        bound = list(dict.fromkeys(bound))
    return bound


def _decorated(stmt, bound: list) -> list:
    """What the def or class `stmt` is read as binding its name to, from `bound` before it.
    Of its decorators ending in `.setter` or `.deleter`, as a property's do, the first listed
    decides, whatever else decorates it: on the def's own name it keeps the property and its
    docstring, so the name stays bound as it was; on anything else it binds what is not read.
    Any other def or class is read by its own docstring, which `property`, a property's
    `.getter`, `staticmethod` and `classmethod` keep; what any other decorator returns is not
    looked at."""
    for deco in stmt.decorator_list:
        if isinstance(deco, ast.Attribute) and deco.attr in ("setter", "deleter"):
            return bound if getattr(deco.value, "id", None) == stmt.name else [_UNREAD]
    return [stmt]


def _names_defined(parsed: tuple, names: list[str]) -> str | None:
    """None when the parsed file defines `names` (any classes, then the test), else why not.

    A method may come from a base class: a base the same file defines is searched too, and one
    imported from elsewhere cannot be read here, so a name it might supply is not reported."""
    rel, module, classes, why = parsed
    if module is None:
        return why
    owner, scope = None, module.body
    for i, name in enumerate(names):
        hit = next((n for n in scope if isinstance(n, _TEST_DEFS) and n.name == name), None)
        if hit is None and owner is not None:
            hit = _inherited(owner, name, classes, set())
        if hit is True:
            return None
        if hit is None:
            kind = "test" if i == len(names) - 1 else "class"
            return f"no {kind} {name} in " + (f"{names[i - 1]} in {rel}" if i else rel)
        owner, scope = hit, getattr(hit, "body", [])
    return None


def _inherited(cls, name: str, classes: dict, seen: set):
    """The definition of `name` that class `cls` inherits from a base this file defines; True
    when a base the file does not define might supply it; None when no base can."""
    for base in getattr(cls, "bases", []):
        bname = base.attr if isinstance(base, ast.Attribute) else getattr(base, "id", None)
        if bname in (None, "TestCase", "object") or bname in seen:
            continue
        seen.add(bname)
        owner = classes.get(bname)
        if owner is None:
            return True
        hit = (next((n for n in owner.body if isinstance(n, _TEST_DEFS) and n.name == name), None)
               or _inherited(owner, name, classes, seen))
        if hit:
            return hit
    return None


def ts_check(spec_path: Path | str, verify_report: Path | str | None = None,
             root: Path | str | None = None) -> list[dict]:
    """Validate a test-spec's AC Coverage Matrix is not decorative: every AC row
    must map a Test Case and carry a passing Status, and no placeholders may remain. The
    matrix authored before code is what makes the AC and its test converge by construction.
    When `verify_report` is given, also cross-check: an AC the matrix calls passing but the
    verify-report marks failing is flagged (the matrix cannot claim green over a red runner).
    Returns a list of {ac, issue} findings (empty = the matrix is complete and honest).

    A passing row whose Test Cases cell names a pytest node id (`file.py::Class::test`) is
    resolved against the tree under `root` (default: the project the spec sits in), and a node
    id whose file or names nothing there defines is a finding naming the row: a Pass over a
    test nobody can run is the decorative matrix this check exists to stop. A cell naming no
    test file is a manual check and is not resolved.

    A spec with NO matrix is a finding, not a clean result. Zero rows and zero findings was
    the same output a fully mapped matrix produces, so a spec asserting no coverage was
    indistinguishable from one asserting complete coverage. Absence is read as NOT YET
    WRITTEN: of the three things it could mean - unwritten, malformed, or deliberately not
    applicable - only the last is clean, and a deliberate exemption is a decision somebody
    made, which nothing that is simply absent can evidence. A matrix table present but
    holding no AC rows is the same nothing and reports the same way, or the finding could be
    silenced with two lines that assert nothing.

    A spec that could not be read is a refusal, never a clean matrix - the two ways of
    failing to read one are kept apart because their callers differ:
      * ABSENT (no such file, or a directory) -> FileNotFoundError. A path that is not
        there is a broken invocation, and every caller must see that rather than [].
      * PRESENT but not valid UTF-8 -> a returned finding naming the file. A scanner
        walking a whole tree has to survive one wreck, so this one does not raise; it
        still makes the result non-empty, so nothing reads it as a passing matrix.
    """
    p = Path(spec_path)
    if not p.is_file():
        raise FileNotFoundError(outside_text.own("no test-spec file at {p}", p=p))
    text = _read_body(p)
    if not text and p.stat().st_size:
        return [{"ac": "-", "issue": f"spec is unreadable or not valid UTF-8: {p}"}]
    failed_in_report = _report_failed_acs(verify_report) if verify_report else set()
    tree = _TestTree(Path(root) if root is not None else sdlc_md.discover_root(p.parent))
    issues: list[dict] = []
    matrices = 0   # matrix TABLES found
    acs = 0        # AC rows read out of them
    def _matrix_header(cells: list) -> bool:
        low = [c.strip().lower() for c in cells]
        return "ac" in low and ("test cases" in low or "test case" in low)
    for tbl in sdlc_md.iter_tables(text, header_predicate=_matrix_header):
        if tbl["header"] is None or not _matrix_header(tbl["header"]):
            continue  # only the AC Coverage Matrix table(s); later tables never bleed in
        matrices += 1
        low = [c.strip().lower() for c in tbl["header"]]
        cols = {n: low.index(n) for n in ("ac", "test cases", "test case", "status") if n in low}
        story_col = low.index("story") if "story" in low else None
        for _ln, cells in tbl["rows"]:
            ac = cells[cols["ac"]].strip() if cols["ac"] < len(cells) else ""
            if not ac or ac.lower() == "ac":
                continue
            acs += 1
            if "{{" in "|".join(cells):
                issues.append({"ac": ac, "issue": "unfilled placeholder in the matrix row"})
                continue
            tc_col = cols.get("test cases", cols.get("test case"))
            tc = cells[tc_col].strip() if tc_col is not None and tc_col < len(cells) else ""
            st = cells[cols["status"]].strip() if "status" in cols and cols["status"] < len(cells) else ""
            # Story-qualify the cross-check key so a merged report matches THIS row's story,
            # not any story that happens to share the AC id.
            sid = _row_story_id(cells[story_col]) if story_col is not None and story_col < len(cells) else ""
            key = f"{sid}::{ac.upper()}" if sid else ac.upper()
            if not tc or tc in {"--", "-", "tbd", "TBD"}:
                issues.append({"ac": ac, "issue": "no test case mapped"})
            elif st.lower() not in _PASS_TOKENS:
                issues.append({"ac": ac, "issue": f"status {st!r} is not passing"})
            elif key in failed_in_report:
                issues.append({"ac": ac, "issue": "matrix says passing but the verify-report marks it failing"})
            else:
                row = f"the {sid} row" if sid else "the row"
                for node, why in tree.unresolved(tc):
                    issues.append({"ac": ac, "issue": f"{row} is marked {st} but names `{node}`, "
                                                      f"which nothing in the tree defines: {why}"})
    if not matrices:
        issues.append({"ac": "-", "issue": _no_matrix_issue(text)})
    elif not acs:
        issues.append({"ac": "-", "issue": "the AC Coverage Matrix has no AC rows - a header "
                                           "with nothing under it maps no AC to any test"})
    return issues


def _no_matrix_issue(text: str) -> str:
    """Why the spec has no matrix, in the terms of the repair it needs.

    A heading with nothing parseable under it is a BROKEN section (wrong columns, or prose
    where the table should be); no heading at all is one nobody has written yet. Both are
    findings and neither is clean, but telling them apart is the difference between "fix the
    columns" and "write the matrix", and the reader cannot see which from the file.
    """
    if _MATRIX_HEADING_RE.search(text):
        return ("an AC Coverage Matrix heading with no matrix table under it - the table "
                "needs an `AC` column and a `Test Cases` column")
    return ("no AC Coverage Matrix section - the spec never says which test case covers "
            "which AC, so it asserts no coverage at all")


def epic_stories(repo_root: Path | str, epic_id: str) -> list[Path]:
    """Story files whose `Epic:` field links to `epic_id`, sorted by id. The same epic
    membership rule `epic_test_spec_check` uses for test-specs, applied to stories - so the
    matrix scaffold covers exactly the stories that belong to the epic, no more, no less."""
    root = Path(repo_root)
    eid = sdlc_md.norm_id(epic_id)
    out: list[Path] = []
    for p in sdlc_md.artifact_files("story", root):
        ef = sdlc_md.extract_field(sdlc_md.read_text_safe(p), "Epic") or ""
        m = sdlc_md.ID_SEARCH_RE.search(ef)
        if m and sdlc_md.norm_id(m.group(0)) == eid:
            out.append(p)
    return out


def scaffold_ac_matrix(repo_root: Path | str, epic_id: str) -> str:
    """Render an AC Coverage Matrix pre-filled with one row per AC across the epic's stories.

    Every AC in every story of the epic becomes exactly one row (Story, AC id, Description),
    with Test Cases and Status left blank for the model to map - determinism in the script,
    judgement in the model. The header matches the canonical matrix
    (`reference-test-spec.md`) so `ts-check` validates it unchanged once the model fills the
    two blank columns. This removes the manual AC hand-extraction the design rung otherwise
    requires (the missed-AC coverage gap the matrix exists to prevent).
    """
    header = ["Story", "AC", "Description", "Test Cases", "Status"]
    rows = [sdlc_md.join_row(header),
            sdlc_md.join_row(["---"] * len(header))]
    for story in epic_stories(repo_root, epic_id):
        story_id = sdlc_md.extract_record_id(story.stem) or story.stem
        for block in criteria_blocks(sdlc_md.read_text_safe(story)):
            rows.append(sdlc_md.join_row([story_id, block.ac_id, block.title, "", ""]))
    return "### AC Coverage Matrix\n\n" + "\n".join(rows) + "\n"


#: Where the lane's measured yield accumulates, under `.local/` like every other hook-written
#: record. An earlier accumulator in this project wrote to a TRACKED path and dirtied the tree
#: on every commit with a file the author never touched; this follows the fix for that.
_LANE_YIELD_REL = "sdlc-studio/.local/lane-check-yield.json"


def cmd_lane_check(args: argparse.Namespace) -> int:
    """Report criteria verified only through the library. REPORTS, never fails.

    Ships advisory while its yield is measured, on the same terms the claim-drift lane shipped
    under: a new blocking check on a gate already over its ceiling earns its place on a number
    rather than on assertion.
    """
    root = Path(args.root)
    # BUGS ARE IN SCOPE. The sweep globbed `stories/US*.md` only, so every bug was outside the
    # count a blocking decision would rest on - and `--ids BG0487` printed "0 unit(s)" rather
    # than saying the type was out of scope, which reads as a clean bill of health for a unit
    # nothing looked at. Bugs carry executable criteria and reach a terminal status through the
    # same gate, so a lane that judges one and silently omits the other is measuring half the
    # corpus while reporting a whole-corpus number.
    units = sorted((root / "sdlc-studio" / "stories").glob("US*.md"))
    units += sorted((root / "sdlc-studio" / "bugs").glob("BG*.md"))
    units = [u for u in units if not u.name.startswith("_")]
    if getattr(args, "ids", None):
        wanted = {i.strip().upper() for i in args.ids.split(",") if i.strip()}
        units = [s for s in units
                 if (sdlc_md.extract_record_id(s.stem) or "").upper() in wanted]
    findings = lane_check(root, units)
    for f in findings:
        outside_text.tell(
            "LANE-CHECK: {unit} {ac} -> {why}",
            unit=f['unit'],
            ac=f['ac'],
            why=f['why'],
            to=sys.stderr)
    try:
        import json as _json  # noqa: PLC0415
        path = root / _LANE_YIELD_REL
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            raw = path.read_text(encoding="utf-8")  # bare-read-ok: own JSON accumulator
            rec = _json.loads(raw)
        except (OSError, ValueError):
            rec = {"runs": 0, "findings": 0}
        rec["runs"] = int(rec.get("runs", 0)) + 1
        rec["findings"] = int(rec.get("findings", 0)) + len(findings)
        path.write_text(_json.dumps(rec, indent=2), encoding="utf-8")
    except OSError:
        pass
    if not findings:
        outside_text.tell(
            "lane-check: {count} unit(s), no library-only verifiers",
            count=len(units))
    return 0  # ADVISORY - the exit code is never the finding


def cmd_scaffold(args: argparse.Namespace) -> int:
    """Emit the pre-filled AC Coverage Matrix for an epic to stdout (or a file)."""
    repo_root = resolve_root(args)
    matrix = scaffold_ac_matrix(repo_root, args.epic)
    if getattr(args, "out", None):
        out = under_root(repo_root, args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        sdlc_md.atomic_write(out, matrix)
        outside_text.tell("wrote {out}", out=out)
    else:
        print(matrix, end="")
    return 0


EPIC_TS_KEY = "quality.epic_requires_test_spec"


def epic_ts_enforced(repo_root: Path | str) -> bool:
    """Does a failing epic-scope test-spec check GATE this project?
    `quality.epic_requires_test_spec` in `sdlc-studio/.config.yaml`, default true.

    The key was documented as the opt-out from the epic-scope requirement and read by nothing,
    so a project staging the migration set it in good faith and got no effect and no warning.
    It is read here, once, and the reading is what the documentation now describes.

    Only a real YAML boolean decides. A value that is not one (`maybe`, `"false"`, a list) is
    the same failure in miniature - a setting acted on that cannot be honoured - so it WARNS on
    stderr and falls back to enforcing. Guessing that a non-boolean meant "off" would silently
    drop the gate on a typo; the safe direction is the documented default.
    """
    val = sdlc_md.project_override(repo_root, EPIC_TS_KEY, True)
    if isinstance(val, bool):
        return val
    outside_text.tell(
        "warning: {epic_ts_key}: {val} is not true or false; the epic-scope test-spec "
        "requirement stays enforced (set the key to a boolean to change it)",
        epic_ts_key=outside_text.trusted(EPIC_TS_KEY, "word"),
        val=repr(val),
        to=sys.stderr)
    return True


def epic_test_spec_check(repo_root: Path | str, epic_id: str) -> dict:
    """Epic-scope test-spec requirement: an epic must have a test-spec (linked by its
    `Epic:` field) whose AC Coverage Matrix passes `ts-check`. Reuses `ts_check` - no new
    verification logic.

    Returns {epic, ok, specs, issues, enforced}. `ok` is the check's own verdict and never
    moves with configuration - the findings are the findings. `enforced` is
    `quality.epic_requires_test_spec` (default true), and it is what decides whether a false
    `ok` gates: `epic-ts` exits 1 only when the check failed AND the project enforces,
    otherwise it prints the same findings as advisory and exits 0. That split is the opt-out a
    project mid-migration needs - it can see the specs it owes without the gate stopping it.

    The check is epic-scope by construction: it is reached only through `epic-ts --epic`, so
    single-story work (`story implement`) never invokes it.
    """
    root = Path(repo_root)
    eid = sdlc_md.norm_id(epic_id)
    specs = []
    for p in sdlc_md.artifact_files("test-spec", root):
        ef = sdlc_md.extract_field(sdlc_md.read_text_safe(p), "Epic") or ""
        m = sdlc_md.ID_SEARCH_RE.search(ef)
        if m and sdlc_md.norm_id(m.group(0)) == eid:
            specs.append(p)
    enforced = epic_ts_enforced(root)
    if not specs:
        return {"epic": epic_id, "ok": False, "specs": [], "enforced": enforced,
                "issues": [{"issue": "no test-spec links to this epic (epic-scope TS required)"}]}
    issues = [{**i, "spec": sp.name} for sp in specs for i in ts_check(sp, root=root)]
    return {"epic": epic_id, "ok": not issues, "specs": [s.name for s in specs],
            "issues": issues, "enforced": enforced}


def cmd_epic_ts(args: argparse.Namespace) -> int:
    r = epic_test_spec_check(resolve_root(args), args.epic)
    advisory = not r["ok"] and not r["enforced"]
    if args.format == "json":
        print(json.dumps(r, indent=2))
    else:
        for it in r["issues"]:
            print(f"  {it.get('spec', args.epic)}: {it.get('ac', '')} {it['issue']}")
        # A FAIL that exits 0 must say why on the same line as the verdict. An exit code
        # that disagrees with the printed word, with the reason nowhere, reads as a bug.
        why = f" - advisory only ({EPIC_TS_KEY}: false)" if advisory else ""
        outside_text.tell(
            "epic-ts: {epic} {value} ({count} spec(s)){why}",
            epic=args.epic,
            value=outside_text.own("OK") if r['ok'] else outside_text.own("FAIL"),
            count=len(r['specs']),
            why=why)
    return 0 if (r["ok"] or advisory) else 1


def cmd_ts_check(args: argparse.Namespace) -> int:
    repo_root = resolve_root(args)
    spec = under_root(repo_root, args.spec)
    report = under_root(repo_root, args.verify_report) if args.verify_report else None
    try:
        issues = ts_check(spec, report, root=repo_root)
    except FileNotFoundError as exc:
        # Exit 2 (a broken invocation), never 1 (a matrix with findings) and never 0. The
        # resolved path is named because that is the only way the caller can see WHICH
        # path was wrong when --spec was relative to a root it did not expect.
        outside_text.tell("error: {exc}", exc=exc, to=sys.stderr)
        return 2
    if args.format == "json":
        print(json.dumps(issues, indent=2))
        return 1 if issues else 0
    for it in issues:
        print(f"  {it['ac']}: {it['issue']}")
    # "finding(s)", not "incomplete matrix row(s)": an unreadable spec is one finding and
    # no rows at all, and the summary must not describe it as a row it never read.
    outside_text.tell("ts-check: {count} finding(s) in {name}", count=len(issues), name=spec.name)
    return 1 if issues else 0


#: Padding a `reason` may not count towards its substance.
_REASON_FILLER = re.compile(r"^(?:n/?a|tbd|todo|none|see above|as above|-+|\.+)$", re.I)


def _reason_substance(reason: str) -> str:
    """The part of a `reason` that carries meaning: punctuation and filler stripped.

    A one-character `-` passed a non-blank check, so the floor is measured on what is left after
    the padding comes off rather than on the raw length.
    """
    text = " ".join((reason or "").split())
    if _REASON_FILLER.match(text):
        return ""
    return re.sub(r"[^0-9a-z]", "", text, flags=re.I)


def dup_group_key(verifier: str) -> str:
    """The identity a shared-selector group is keyed on: whitespace normalised, VERB lowercased.

    The verb is lowercased because the DSL lowercases it before dispatch, so `PyTest x` and
    `pytest x` run the IDENTICAL command. Comparing them case-sensitively made a case-only twin
    of a baselined selector a group of one under each spelling, reported as no duplicate at all.
    Only the leading token is folded: the rest is paths and node ids, and those are
    case-sensitive on every filesystem that matters.
    """
    parts = " ".join((verifier or "").split()).split(" ", 1)
    if not parts or not parts[0]:
        return ""
    head = parts[0].lower()
    written = head if len(parts) == 1 else f"{head} {parts[1]}"
    # Grouped on the command that RUNS, not the one that was typed. Two criteria can name the
    # identical run in different words - a flag written in a different order, a `-q` the runner
    # supplies anyway - and on the written string they formed a group of one under each spelling
    # and were reported as no duplicate at all. Two criteria sharing a selector cannot both
    # discriminate, whichever way each was spelled.
    #
    # Falls back to the written form whenever the expression does not resolve: an unrecognised
    # head is an invalid verifier reported elsewhere, and inventing a key for it here would
    # group two unrelated broken lines together.
    try:
        kind, cmd = _build_command(written)
    except (ValueError, OSError):
        return written
    if not isinstance(cmd, list) or not cmd:
        return written
    # Flags sorted and de-duplicated; positionals kept in order, because their order is what
    # distinguishes one selector from another. Deliberately conservative: this decides only what
    # counts as the SAME command, and over-merging would hide a real pair of distinct criteria.
    flags = sorted({a for a in cmd[1:] if a.startswith("-")})
    positional = [a for a in cmd[1:] if not a.startswith("-")]
    return " ".join([kind, *flags, *positional])


def cmd_lint(args: argparse.Namespace) -> int:
    """Flag Verify lines that would fall through to `shell` but look like a
    mis-written runner invocation. Catches the AC↔test drift at author time
    instead of discovering it 0/7 at verify time.

    Advisory EXCEPT for the markdown-evidence and stacked-verifier refusals, which exit
    non-zero: that class has already shipped four false passes past a human review, so an
    advisory it can be walked past is what already failed. The refusals apply while the
    artefact is still being authored - any NON-TERMINAL status for its type, so an Open bug and
    an In Progress story are linted, not only Draft and Ready - past that the criterion has
    shipped and refusing it retrospectively blocks a lint run over history without helping
    anyone."""
    repo_root = resolve_root(args)
    paths = [Path(args.story)] if args.story else list(walk_stories(under_root(repo_root, args.dir)))
    if getattr(args, "bugs", False) and not args.story:
        # `sdlc-studio/bugs` too, as `stamps --bugs` already scans it.
        # `("BG",)`, because `walk_stories` defaults to stories alone - passing the bugs
        # DIRECTORY without the prefix yields nothing and the scan silently covers no bugs,
        # which is the exemption-by-omission this flag exists to close.
        paths += list(walk_stories(under_root(repo_root, "sdlc-studio/bugs"), prefixes=("BG",)))
    flagged = 0
    refused = 0
    whole_refused = 0
    refuse_whole = whole_suite_refused(repo_root)
    live_patterns = live_identifier_patterns(repo_root)
    live_refused = 0
    refuse_live = live_identifier_refused(repo_root) if live_patterns else False
    for p in paths:
        if not p.exists():
            continue
        text = sdlc_md.read_text_safe(p)
        raw_status = (sdlc_md.extract_field(text, "Status") or "").strip()
        authoring = _still_authoring(p.name, raw_status)
        for ac_id, heading in misplaced_criteria(text):
            outside_text.tell(
                "{name} {ac_id}: unreviewable - sits under `## {value}`, outside `## Acceptance "
                "Criteria`: the runner skips it, the brief never shows it and the Done gate "
                "refuses it - move it into the section",
                name=p.name,
                ac_id=ac_id,
                value=heading or outside_text.own("(no heading)"))
        for lineno, heading, expr in stray_verify_lines(text):
            flagged += 1
            outside_text.tell(
                "{name}:{lineno}: Verify line {expr} sits under `## {value}`, outside `## "
                "Acceptance Criteria`: no criterion holds it and no run executes it - move it "
                "into a criterion, or reword it so it is not a `**Verify:**` line",
                name=p.name,
                lineno=lineno,
                expr=repr(expr),
                value=heading or outside_text.own("(no heading)"))
        for block in criteria_blocks(text):
            stacked = lint_stacked_verifiers(block) if authoring else None
            if stacked:
                refused += 1
                outside_text.tell(
                    "{name} {ac_id}: REFUSED: {stacked}",
                    name=p.name,
                    ac_id=block.ac_id,
                    stacked=stacked)
        text_lines = text.splitlines()
        for line_idx, line in enumerate(text_lines):
            m = VERIFY_RE.match(line)
            if not m:
                continue
            expr = m.group(2).strip()
            whole = lint_whole_suite(expr) if authoring else None
            escape = whole_suite_escape(text_lines, line_idx) if whole else None
            if whole and not escape:
                why = whole if escape is None else f"the `Whole-suite:` line names no reason; {whole}"
                if refuse_whole:
                    whole_refused += 1
                    outside_text.tell(
                        "{name}: {expr}\n    -> REFUSED: whole-suite: {why}",
                        name=p.name,
                        expr=repr(expr),
                        why=why)
                else:
                    flagged += 1
                    outside_text.tell(
                        "{name}: {expr}\n    -> whole-suite: {why}",
                        name=p.name,
                        expr=repr(expr),
                        why=why)
            for hit in (lint_live_identifiers(expr, repo_root, live_patterns) if authoring else []):
                if refuse_live:
                    live_refused += 1
                    outside_text.tell(
                        "{name}: {expr}\n    -> REFUSED: live-identifier: {hit}",
                        name=p.name,
                        expr=repr(expr),
                        hit=hit)
                else:
                    flagged += 1
                    outside_text.tell(
                        "{name}: {expr}\n    -> live-identifier: {hit}",
                        name=p.name,
                        expr=repr(expr),
                        hit=hit)
            markdown_only = (lint_markdown_evidence(expr, repo_root)
                             if authoring and not refusal(text, expr, repo_root, p) else None)
            if markdown_only:
                refused += 1
                outside_text.tell(
                    "{name}: {expr}\n    -> REFUSED: {markdown_only}",
                    name=p.name,
                    expr=repr(expr),
                    markdown_only=markdown_only)
            reason = lint_verifier(expr)
            if reason:
                flagged += 1
                print(f"{p.name}: {expr!r}\n    -> {reason}")
            availability = lint_runner_available(expr)
            if availability:
                flagged += 1
                print(f"{p.name}: {expr!r}\n    -> {availability}")
    dupes = duplicate_verifiers(paths)
    # UNANSWERABLE groups, derived here by asking the resolver - never read from a list in a
    # document. `selector_resolves` answers None for a verifier whose selector no collection can
    # decide (`manual`, `grep`, `shell`, an absent runner), and a group of those cannot be split
    # into discriminating halves because nothing can say what either half selects. Deriving it at
    # lint time means a group that becomes answerable - or stops being - moves in and out of the
    # set without anybody editing prose, which a hand-kept list could never manage.
    unanswerable = []
    for d in dupes:
        if selector_resolves(d["verifier"]) is None:
            unanswerable.append(d)
    unanswerable_keys = {d["verifier"] for d in unanswerable}
    for d in dupes:
        flagged += 1
        if d["verifier"] in unanswerable_keys:
            continue
        outside_text.tell(
            "duplicate verifier across {count} ACs: {verifier}\n    -> {value}\n    -> two ACs "
            "sharing a selector cannot both discriminate - a regression in either fails both, "
            "and neither says which",
            count=len(d['acs']),
            verifier=repr(d['verifier']),
            value=', '.join(d['acs']))
    if unanswerable:
        # ONE LINE PER MEMBER, with the verb that makes it unanswerable and every AC claiming
        # it. A count cannot be taken apart: a reader told "6 groups are exempt" cannot see
        # which, so cannot tell an exemption that is still true from one that quietly stopped
        # being. Each line is the whole fact.
        outside_text.tell(
            "unanswerable duplicate group(s) - no collection can decide what these select, so "
            "they cannot be split into discriminating halves:")
        for d in unanswerable:
            verb = (d["verifier"].split() or ["?"])[0]
            outside_text.tell(
                "    [{verb_}] {verifier}\n        claimed by: {value}",
                verb_=verb,
                verifier=repr(d['verifier']),
                value=', '.join(d['acs']))
    outside_text.tell(
        "verify-lint: {flagged} suspicious Verify line(s) (advisory)",
        flagged=flagged)
    if whole_refused:
        outside_text.tell(
            "verify-lint: {whole_refused} whole-suite Verify line(s) REFUSED on a story "
            "still being authored ({WHOLE_SUITE_KEY} is on): narrow each one, or record why "
            "the whole suite is the subject",
            whole_refused=whole_refused,
            WHOLE_SUITE_KEY=outside_text.trusted(WHOLE_SUITE_KEY, "word"),
            to=sys.stderr)
    if live_refused:
        outside_text.tell(
            "verify-lint: {live_refused} live-identifier hit(s) REFUSED in a test file a "
            "story still being authored verifies with ({LIVE_ID_KEY} is on): use a fixture "
            "identifier",
            live_refused=live_refused,
            LIVE_ID_KEY=outside_text.trusted(LIVE_ID_KEY, "word"),
            to=sys.stderr)
    if refused:
        outside_text.tell(
            "verify-lint: {refused} markdown-only verifier(s) REFUSED on a story still being "
            "authored - each proves a sentence was written, not that the behaviour exists",
            refused=refused,
            to=sys.stderr)
    return 1 if (refused or whole_refused or live_refused) else 0


class StagedGitError(RuntimeError):
    """`stamps --staged` could not get an answer it can judge: git failed, a staged blob does not
    parse, or is not UTF-8 text. Refused, never read as nothing staged or as resolved."""


#: A Python test file, by name: the shapes this repository's selectors point at. `conftest.py`
#: is deliberately outside it - a selector never names one.
_TEST_FILE_RE = re.compile(r"(^|/)test[^/]*\.py$")


def _first_line(text: str) -> str:
    lines = [ln for ln in (text or "").strip().splitlines() if ln.strip()]
    return lines[0] if lines else "no output"


def _staged_test_files(root) -> tuple:
    """`({relpath: status}, {old: new})` for every staged Python test file, read from the INDEX.

    A rename (`R`) contributes its OLD path as `D` and its new path as `A`, and records the
    pair, because the old name is what a stamped selector still points at and the refusal
    should name where it went. Classified here, BEFORE any `git show`, so a deletion is judged
    as a deletion rather than as a blob git cannot show.
    """
    try:
        cp = subprocess.run(["git", "diff", "--cached", "--name-status", "-M"], cwd=str(root),
                            capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError) as exc:
        raise StagedGitError(outside_text.own(
                "git could not answer `git diff --cached --name-status`: {exc}",
                exc=exc)) from exc
    if cp.returncode != 0:
        raise StagedGitError(outside_text.own(
                "git could not answer `git diff --cached --name-status` (rc {returncode}): "
                "{value}",
                returncode=cp.returncode,
                value=_first_line(cp.stderr)))
    out: dict = {}
    renamed: dict = {}
    for line in cp.stdout.splitlines():
        parts = line.split("\t")
        if not parts or not parts[0]:
            continue
        status = parts[0][0]
        if status == "R" and len(parts) >= 3:
            old, new = parts[1], parts[2]
            if _TEST_FILE_RE.search(old):
                out[old] = "D"
                renamed[old] = new
            if _TEST_FILE_RE.search(new):
                out[new] = "A"
        elif len(parts) >= 2 and _TEST_FILE_RE.search(parts[-1]):
            out[parts[-1]] = status
    return out, renamed


def _blob_text(root, rel: str, ref: str = ":"):
    """The bytes of `rel` at `ref` decoded as UTF-8 - `:` for the INDEX (the staged bytes, never
    HEAD's and never the working tree's), `HEAD:` for the last commit. None when HEAD has no such
    path (a file this commit adds has nothing to compare against). A failed call on the index,
    or a blob that is not UTF-8 text, is refused naming the file."""
    try:
        cp = subprocess.run(["git", "show", f"{ref}{rel}"], cwd=str(root),
                            capture_output=True, timeout=60)
    except (OSError, subprocess.SubprocessError) as exc:
        raise StagedGitError(outside_text.own(
                "git could not answer `git show {ref}{rel}`: {exc}",
                ref=ref,
                rel=rel,
                exc=exc)) from exc
    if cp.returncode != 0:
        if ref != ":":
            return None
        raise StagedGitError(outside_text.own(
                "git could not answer `git show :{rel}` (rc {returncode}): {value}",
                rel=rel,
                returncode=cp.returncode,
                value=_first_line(cp.stderr.decode('utf-8', 'replace'))))
    try:
        return cp.stdout.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise StagedGitError(outside_text.own(
                "the blob of {rel} at {value} is not UTF-8 text, so no selector naming it can be "
                "judged - fix the file before committing it",
                rel=rel,
                value=ref or outside_text.own("the index"))) from exc


def _ast_nodes(text: str):
    """Every selector-addressable node in a test module's source, by AST, mapped to the dump of
    its parsed body: `name` for a module-level function or class, `Class::method` for a method,
    async or not. None when the text does not parse. Parsing rather than collecting, because
    collection needs the module's imports and a blob at a flat path has none of them. The dump
    is the node's own parsed body with no line numbers and no comments: whitespace, comments
    and moved lines leave it equal, a docstring edit changes it, and a change to a helper or
    `setUp` the node calls does not."""
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return None
    names: dict = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            names[node.name] = ast.dump(node)
        elif isinstance(node, ast.ClassDef):
            names[node.name] = ast.dump(node)
            for sub in node.body:
                if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    names[f"{node.name}::{sub.name}"] = ast.dump(sub)
    return names


def _selector_parts(expr: str, cwd) -> tuple:
    """`(test file, node address or None, -k pattern or None)` for a pytest selector - the four
    shapes the corpus holds: a bare path, `path::name`, `path::Class::test`, `path -k pattern`."""
    target, test_file = _selector_target(expr, cwd)
    if test_file is None:
        return (None, None, None)
    node = target if "::" in target else None
    kpat = None
    try:
        _kind, argv = _build_command(expr, cwd=cwd)
    except Exception:  # noqa: BLE001 - a selector that will not build has no pattern
        argv = None
    if isinstance(argv, list) and "-k" in argv:
        i = argv.index("-k")
        kpat = argv[i + 1] if i + 1 < len(argv) else None
    return (test_file, node, kpat)


def _selector_live(test_file: str, node, kpat, names) -> bool:
    """Does a selector still select something in a module whose nodes are `names`?"""
    if node is not None:
        return node.split("::", 1)[1] in names
    if kpat:
        ids = [f"{test_file}::{n}" for n in names]
        return _k_selects(kpat, ids)
    return True  # a bare path selects whatever the file holds, while the file is there


#: The marker a criterion's heading line opens with: `### `, `- `, `- [x] `, then the bold id.
_CRITERION_LEAD_RE = re.compile(r"^\s*(?:#+\s+|[-*]\s+(?:\[[ xX]\]\s+)?)?(?:AC\d+[a-z]?)?[\s:.-]*")


def _criterion_words(block: "ACBlock", text: str) -> str:
    """The words a criterion carries, on one line. The parsed title when there is one; else the
    text inside its heading line (`- [x] **AC1: words.**` parses with an empty title); else the
    Given/When/Then lines between its heading and its first Verify line (`### AC1` over bullets)."""
    if block.title.strip():
        return " ".join(block.title.split())
    lines = text.splitlines()
    end = block.verify_line if block.verify_line is not None else block.heading_line + 1
    body = [_CRITERION_LEAD_RE.sub("", ln.replace("**", ""), count=1)
            for ln in lines[block.heading_line:end]]
    return " ".join(body[0].split()) or " ".join(" ".join(body[1:]).split())


def _selector_changed(verifier: str, root, statuses, index_nodes, head_nodes) -> bool:
    """Does `verifier` select a node that is in both HEAD and the index with a different parsed
    body? A node the index no longer holds is not changed but gone, which the orphan check
    judges; a file new in the index has nothing to compare against."""
    test_file, node, kpat = _selector_parts(verifier, root)
    if test_file is None or statuses.get(test_file, "D") == "D":
        return False
    before, after = head_nodes.get(test_file), index_nodes[test_file]
    if not before:
        return False
    changed = {n for n, body in after.items() if n in before and before[n] != body}
    return bool(changed) and _selector_live(test_file, node, kpat, changed)


def staged_stamps(root) -> tuple:
    """`(exit code, output lines)` for `stamps --staged`: every stamped criterion whose selector
    names a STAGED test file, judged against the index blob.

    Nothing is read from the corpus until a staged test file is known to exist, so a commit that
    stages no test costs no sweep. With one staged, each stamped selector naming it is resolved by
    AST over the staged bytes. A selector dead in the index is then resolved against HEAD's bytes
    too: one that was live at HEAD is ORPHANED BY THIS COMMIT and refuses; one already dead at
    HEAD is reported and never refused, because a pre-existing finding does not hold the gate -
    the scheduled corpus lane counts it against its baseline. A staged deletion or rename makes
    every selector naming the old path dead, named as such with the new path when there is one.

    A selector still live whose node's parsed body differs from HEAD's lists its criterion's id
    and words under a `re-read` heading: the test changed, so the words it stamps may no longer
    hold. Advisory - it never changes the exit code.
    """
    root = Path(root)
    statuses, renamed = _staged_test_files(root)
    if not statuses:
        return 0, [outside_text.own("verify-stamps: staged: no test file staged - 0 stamped "
                                    "selector(s) checked, no artefact read")]
    index_nodes: dict = {}
    head_nodes: dict = {}
    for rel, status in statuses.items():
        if status != "D":
            parsed = _ast_nodes(_blob_text(root, rel, ":"))
            if parsed is None:
                raise StagedGitError(outside_text.own(
                        "the staged blob of {rel} does not parse as Python, so no selector "
                        "naming it can be judged - fix the file before committing it",
                        rel=rel))
            index_nodes[rel] = parsed
        try:
            head_text = _blob_text(root, rel, "HEAD:")
        except StagedGitError:
            head_text = None   # unreadable at HEAD: nothing there was live, so nothing is pre-existing
        head_nodes[rel] = None if head_text is None else (_ast_nodes(head_text) or {})
    paths = list(walk_stories(under_root(root, "sdlc-studio/stories")))
    bugs = under_root(root, "sdlc-studio/bugs")
    if bugs.is_dir():
        paths += sorted(p for p in bugs.glob("*.md") if not p.name.startswith("_"))
    lines: list = []
    reported: list = []
    reread: list = []
    dead = checked = 0
    for p in paths:
        text = sdlc_md.read_text_safe(p)
        rec = sdlc_md.extract_record_id(p.stem) or p.stem
        for block in criteria_blocks(text):
            if (block.verified_state or "").strip().lower() != "yes" or not block.verifier:
                continue
            changed = [v for v in block.verifiers if _selector_changed(v, root, statuses,
                                                                        index_nodes, head_nodes)]
            if changed:
                reread.append(f"  {rec} {block.ac_id}: {_criterion_words(block, text)}"
                              + "".join(f"\n      {v}" for v in changed))
            test_file, node, kpat = _selector_parts(block.verifier, root)
            if test_file is None or test_file not in statuses:
                continue
            checked += 1
            status = statuses[test_file]
            if status != "D" and _selector_live(test_file, node, kpat, index_nodes[test_file]):
                continue
            at_head = head_nodes.get(test_file)
            if at_head is None or not _selector_live(test_file, node, kpat, at_head):
                reported.append(f"{rec} {block.ac_id}: stamped verified and already dead at HEAD "
                                f"- reported, not refused; the corpus lane counts it\n    {block.verifier}")
                continue
            dead += 1
            if status == "D" and test_file in renamed:
                lines.append(f"{rec} {block.ac_id}: stamped verified, but its test file {test_file} "
                             f"is renamed to {renamed[test_file]} in the index - repoint the "
                             f"selector\n    {block.verifier}")
            elif status == "D":
                lines.append(f"{rec} {block.ac_id}: stamped verified, but its test file "
                             f"{test_file} is deleted in the index\n    {block.verifier}")
            else:
                lines.append(f"{rec} {block.ac_id}: stamped verified, but its verifier selects "
                             f"nothing in the staged {test_file}\n    {block.verifier}")
    lines += reported
    if reread:
        lines.append(f"verify-stamps: staged: re-read - {len(reread)} stamped criterion(s) whose "
                     "test this commit changes; check each still says what its test now checks:")
        lines += reread
    tail = f"; {len(reread)} to re-read above" if reread else ""
    if dead:
        lines.append(f"verify-stamps: staged: {dead} stamped selector(s) orphaned by this commit "
                     f"over {len(statuses)} staged test file(s) - repoint each at the renamed "
                     "node, or restore the test"
                     + (f"; {len(reported)} already dead at HEAD, reported" if reported else "")
                     + tail)
        return 1, lines
    lines.append(f"verify-stamps: staged: {checked} stamped selector(s) over {len(statuses)} "
                 "staged test file(s), every one still resolves"
                 + (f" or was already dead at HEAD ({len(reported)} reported)" if reported else "")
                 + tail)
    return 0, lines


#: The most test files `stamps` collects at once. Measured on this 4-core, 8-thread workstation
#: over the 445 files this repository's stamps name (2026-11-04): eight at a time took 85 s at
#: load 7 to 14 on 648 s of worker time, four took 109 s at load 10 to 17 on 432 s. The check
#: answers to a wall-clock ceiling on a shared machine, so it takes the shorter wall time.
STAMPS_COLLECT_WORKERS = 8


def _stamped_test_files(paths, cwd=None):
    """Yield every test file `unresolvable_stamps` and `dead_k_term_stamps` can ask
    `_collect_nodes` for over `paths`, in the order they read them and as often as the criteria
    name it: for each criterion recorded `yes` whose first Verify line is a `pytest` selector,
    the file `_selector_target` names and the files `_k_term_files` gives. Nothing where no
    `pytest` is on PATH, as those checks then collect nothing."""
    if not shutil.which("pytest"):
        return
    for path in paths:
        text = sdlc_md.read_text_safe(path)
        for block in criteria_blocks(text):
            line = block.verifier or ""
            if ((block.verified_state or "").strip().lower() != "yes" or not line.split()
                    or line.split(None, 1)[0].lower() not in _COLLECTABLE or _is_manual(line)
                    or refusal(text, line, cwd, path)):
                continue
            named = [_selector_target(line, cwd)[1]]
            try:
                _kind, argv = _build_command(line, cwd=cwd)
            except Exception:  # noqa: BLE001 - a selector that will not build names no more
                argv = None
            if isinstance(argv, list):
                named += _k_term_files(argv)[1]
            yield from (test_file for test_file in named if test_file)


class _SideBySideCollection:
    """Collects test files for one working directory ahead of the reads that need them, at most
    `min(cores, workers)` at a time. Each worker thread asks its own `CollectionServer` for `cwd`,
    which stores its answer under the key `_collect_nodes` reads, or runs `_collect_fresh` and
    stores that where no server can start. `submit` queues a file not
    already cached or queued. The first is held back and the workers start with the second, so a
    run naming one file leaves it to `_collect_nodes`. While a file is queued, `_collect_nodes`
    waits for its collection (`_COLLECT_PENDING`). `close` waits for every collection begun,
    drops any not begun, stops every server and forgets the queued files."""

    def __init__(self, cwd, workers: int = STAMPS_COLLECT_WORKERS) -> None:
        self.cwd, self.workers = cwd, workers
        self._key = str(cwd) if cwd else None
        self._held: str | None = None
        self._pool = None
        self._queued: list = []
        self._local, self._servers, self._lock = threading.local(), [], threading.Lock()

    def submit(self, test_file: str) -> None:
        key = (test_file, self._key)
        if key in _COLLECT_CACHE or key in _COLLECT_PENDING or test_file == self._held:
            return
        if self._pool is None:
            if self._held is None:
                self._held = test_file
                return
            from concurrent.futures import ThreadPoolExecutor  # noqa: PLC0415 - needed only here
            self._pool = ThreadPoolExecutor(
                max_workers=max(1, min(os.cpu_count() or 1, self.workers)))
            held, self._held = self._held, None
            self._queue(held)
        self._queue(test_file)

    def _queue(self, test_file: str) -> None:
        key = (test_file, self._key)
        self._queued.append(key)
        _COLLECT_PENDING[key] = self._pool.submit(self._collect, test_file)

    def _collect(self, test_file: str) -> list[str] | None:
        local = self._local
        if not hasattr(local, "server"):
            local.server = CollectionServer.start(self.cwd)
            if local.server is not None:
                with self._lock:
                    self._servers.append(local.server)
        if local.server is not None:
            return local.server.collect(test_file)
        result = _collect_fresh(test_file, self.cwd)
        _COLLECT_CACHE[(test_file, self._key)] = result
        return result

    def close(self) -> None:
        try:
            if self._pool is not None:
                self._pool.shutdown(wait=True, cancel_futures=True)
                self._pool = None
        finally:
            for server in self._servers:
                server.close()
            self._servers.clear()
            for key in self._queued:
                _COLLECT_PENDING.pop(key, None)
            self._queued.clear()


def cmd_stamps(args: argparse.Namespace) -> int:
    """Report stamped-green ACs whose verifier no longer selects anything.

    The routine this condition lacked. A stamp went green for two days against a test that
    did not exist, and nothing looked: freshness compared the AC text, which had not changed,
    and the only thing that would have caught it was a full suite run nobody had reason to do.
    Exits non-zero so it can gate rather than inform.
    """
    repo_root = resolve_root(args)
    if getattr(args, "staged", False):
        try:
            rc, lines = staged_stamps(repo_root)
        except StagedGitError as exc:
            outside_text.refused("verify_ac", f"verify-stamps: staged: refused - {exc}", to=sys.stderr)
            return 2
        for line in lines[:-1]:
            print(line)
        print(lines[-1], file=sys.stderr if rc else sys.stdout)
        return rc
    if args.story:
        # A value that names no file was skipped, so a typo'd id read nothing and reported
        # every verifier resolving. An id resolves to its story or bug; anything else refuses.
        paths = [Path(args.story)]
        if not paths[0].exists():
            rec = sdlc_md.extract_record_id(args.story)
            target = sdlc_md.norm_id(rec) if rec and rec == args.story else None
            paths = [p for p in walk_units(unit_dirs(repo_root, under_root(repo_root, args.dir)))
                     if target and sdlc_md.norm_id(sdlc_md.extract_record_id(p.stem) or "")
                     == target][:1]
            if not paths:
                outside_text.tell(
                    "verify-stamps: no story or bug file at {story}, and no unit with that id "
                    "under {dir} or its sibling bugs/",
                    story=args.story,
                    dir=args.dir,
                    to=sys.stderr)
                return 2
    else:
        paths = list(walk_stories(under_root(repo_root, args.dir)))
    if args.bugs:
        bugs = under_root(repo_root, "sdlc-studio/bugs")
        if bugs.is_dir():
            paths += sorted(p for p in bugs.glob("*.md") if not p.name.startswith("_"))
    # One collection per distinct file either way. Queuing each as it is found and judging beside
    # the collections is what brings the whole corpus inside the release gate's ceiling.
    collections = _SideBySideCollection(repo_root)
    dead = partial = 0
    try:
        for test_file in _stamped_test_files(paths, repo_root):
            collections.submit(test_file)
        for p in paths:
            for row in unresolvable_stamps(p, repo_root):
                dead += 1
                outside_text.tell(
                    "{record} {ac}: stamped verified, but its verifier selects nothing\n    "
                    "{verifier}",
                    record=row['record'],
                    ac=row['ac'],
                    verifier=row['verifier'])
            for row in dead_k_term_stamps(p, repo_root):
                partial += 1
                named = ", ".join(repr(t) for t in row["terms"])
                outside_text.tell(
                    "{record} {ac}: stamped verified, but -k term(s) {named} select nothing - a "
                    "live term hides them\n    {verifier}",
                    record=row['record'],
                    ac=row['ac'],
                    named=named,
                    verifier=row['verifier'])
    finally:
        collections.close()
    if dead:
        outside_text.tell(
            "verify-stamps: {dead} stamped AC(s) resting on a selector that resolves to nothing "
            "- the stamp is STALE, not green",
            dead=dead,
            to=sys.stderr)
    if partial:
        outside_text.tell(
            "verify-stamps: {partial} stamped AC(s) carrying a -k term that selects nothing - "
            "repoint each at the test that replaced it, or retire it",
            partial=partial,
            to=sys.stderr)
    if dead or partial:
        return 1
    outside_text.tell(
        "verify-stamps: {count} file(s) checked, every stamped verifier still resolves",
        count=len(paths))
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    """Print the latest verification report in text or JSON form."""
    report_path = under_root(resolve_root(args), args.report)
    if not report_path.exists():
        outside_text.tell(
            "error: no report at {report_path}. Run `verify_ac.py run` first.",
            report_path=outside_text.trusted(report_path, "place"),
            to=sys.stderr)
        return 2
    data = sdlc_md.read_json(report_path, None)
    if data is None:
        outside_text.tell(
            "error: {report_path} is not valid JSON",
            report_path=report_path,
            to=sys.stderr)
        return 2
    stories = data.get("stories", {})
    total_fail_all = sum(s.get("failed", 0) for s in stories.values())
    if args.format == "json":
        print(json.dumps(data, indent=2))
        return 1 if total_fail_all else 0  # BG0088: JSON mode signals failure like text

    outside_text.tell("generated_at: {value}", value=data.get('generated_at'))
    if not stories:
        outside_text.tell("no stories in report")
        return 0
    total_pass = total_fail = total_manual = total_unspecified = 0
    partly: list[str] = []
    for sid, s in stories.items():
        total_pass += s.get("verified", 0)
        total_fail += s.get("failed", 0)
        total_manual += s.get("manual", 0)
        total_unspecified += s.get("unspecified", 0)
        partly += [f"{sdlc_md.extract_record_id(sid) or sid} {f['ac']}"
                   for f in s.get("failures", []) if f.get("partly_skipped")]
        outside_text.tell(
            "{sid}: ac={value} pass={value2} fail={value3} partly_skipped={value4} "
            "manual={value5} unspecified={value6}",
            sid=sid,
            value=s.get('ac_count', 0),
            value2=s.get('verified', 0),
            value3=s.get('failed', 0),
            value4=s.get('partly_skipped', 0),
            value5=s.get('manual', 0),
            value6=s.get('unspecified', 0))
        for fail in s.get("failures", []):
            outside_text.tell("  FAIL {ac}: {verifier}", ac=fail['ac'], verifier=fail['verifier'])
    print(_total_line(total_pass, total_fail, total_manual, total_unspecified, partly))
    return 1 if total_fail > 0 else 0


def _total_line(passed: int, failed: int, manual: int, unspecified: int,
                partly: list[str]) -> str:
    """The closing `total:` line of `run` and `report`. A partly skipped criterion is counted in
    `fail=` and again on its own, and named, so a gate can say how many of its reds ran only in
    part rather than broke."""
    named = f" (partly skipped: {', '.join(partly)})" if partly else ""
    return (f"total: pass={passed} fail={failed} partly_skipped={len(partly)} "
            f"manual={manual} unspecified={unspecified}{named}")


# -----------------------------------------------------------------------------
# revert-check: do a unit's own verifiers reach its production change?
# -----------------------------------------------------------------------------


def is_test_path(path: str) -> bool:
    """Does this declared path hold TEST code rather than production code?

    Reverting a test file cannot answer the question this check asks. The tests ARE the
    measurement, so removing them removes the instrument rather than the thing under it.
    Decided in ONE place, because a second predicate that disagreed about `tests/helpers.py`
    would let a unit be judged against a surface nobody described - the same two-readers
    defect `_is_markdown` was collapsed to fix.
    """
    parts = str(path).replace("\\", "/").split("/")
    # `testing` is NOT here: `scripts/testing/engine.py` is a plausible production package, and
    # excluding it from a revert would judge a unit against a smaller surface than it declared
    # while reporting nothing. An independent review found that misclassification.
    if any(seg in ("test", "tests", "__tests__") for seg in parts[:-1]):
        return True
    name = parts[-1]
    stem = name.rsplit(".", 1)[0] if "." in name else name
    return (name.startswith("test_") or stem.endswith("_test")
            or stem.endswith(".test") or stem.endswith(".spec"))


def revert_targets(root, text: str) -> dict:
    """A unit's declared `Affects` split into what a revert may touch and what it may not.

    Existence is judged against the REPO ROOT rather than through `sdlc_md.resolve_affects`,
    which also searches the installed skill copy: a file that resolves outside this git tree
    cannot be reverted to a ref of it, and reporting it as revertible would revert nothing
    while claiming to have measured something.
    """
    root = Path(root)
    out: dict = {"production": [], "tests": [], "docs": [], "unresolvable": []}
    for raw in sdlc_md.affects_files(text):
        rel = raw.strip().strip("`")
        if _is_markdown(rel):
            out["docs"].append(rel)
        elif is_test_path(rel):
            out["tests"].append(rel)
        elif _revertible(root, rel):
            out["production"].append(rel)
        else:
            out["unresolvable"].append(rel)
    return out


def _revertible(root: Path, rel: str) -> bool:
    """May this declared path be reverted to a ref of THIS repository, and restored afterwards?

    Every answer here is a refusal to touch the file, and each one is a defect an independent
    review found by trying it rather than by reading:

      * OUTSIDE THE ROOT. `(root / rel)` resolves `..` segments and an absolute `rel` replaces
        the root outright, so `../victim/secret.py` and `/etc/thing` both looked like ordinary
        production files. `git show <ref>:<path>` then fails, the file is deleted as
        "absent at base", and it comes back with the process umask - a private file returned
        group- and world-readable. The docstring above promised this defence and the code did
        not have it.
      * A SYMLINK. `is_file()` follows one, so the link was classified production, deleted and
        recreated as a REGULAR FILE holding its target's bytes. Where the link existed at base,
        `write_bytes` wrote THROUGH it and reverted the target instead of the declared path -
        a wrong measurement, taken in silence.
      * UNREADABLE. The refusal already SAID "not a readable file here" while nothing tested
        readability, and the snapshot then raised out of the command.
    """
    path = root / rel
    try:
        if Path(rel).is_absolute() or not path.resolve().is_relative_to(root.resolve()):
            return False
        if path.is_symlink() or not path.is_file():
            return False
        return os.access(path, os.R_OK | os.W_OK)
    except OSError:
        return False


#: A declared, reasoned exemption from the revert check, e.g.
#: `> **Revert-check-exempt:** AC2 - the paired control asserts the pre-change behaviour`.
EXEMPT_FIELD = "Revert-check-exempt"
_AC_TOKEN_RE = re.compile(r"\bAC\d+\b", re.I)


def revert_exemptions(text: str) -> dict:
    """`{AC id: why}` for each criterion a PRODUCTION-only revert may legitimately leave green.

    One class: a DECLARED `Revert-check-exempt` field carrying a reason with substance. A bare
    id list is malformed and exempts nothing, because a state that costs nothing to enter is
    the state every awkward criterion chooses. A legacy `## Test Plan` row is plain text and
    exempts nothing: a unit's criteria and their Verify selectors are its whole test plan.
    """
    out: dict = {}
    raw = (sdlc_md.extract_field(text, EXEMPT_FIELD) or "").strip()
    if raw:
        ids = [m.upper() for m in _AC_TOKEN_RE.findall(raw)]
        reason = _AC_TOKEN_RE.sub("", raw).strip(" ,;-").strip()
        if ids and len(_reason_substance(reason)) >= 12:
            for ac in ids:
                out.setdefault(ac, f"declared exemption: {reason}")
    return out


#: Every environment variable that can point git at a different repository, index, object
#: store, namespace or path prefix. The FULL list rather than the three-name partial the other
#: read-only callers here carry, and the difference is the reason: they misreport when an escape
#: gets through, this one writes another repository's bytes into a production file.
#: `tools/tests/test_skill_tests_env.py` holds this copy equal to the one every other copy is
#: pinned to, so it cannot drift on its own.
_REPO_LOCATING_GIT_VARS = (
    "GIT_DIR", "GIT_COMMON_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_INDEX_VERSION",
    "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE",
    "GIT_CEILING_DIRECTORIES", "GIT_DISCOVERY_ACROSS_FILESYSTEM", "GIT_PREFIX",
)


def _git_env() -> dict:
    """The environment a git call here must run under.

    `git -C <path>` does NOT override an inherited repo-locating variable, and git hooks export
    them - this repository's own hooks run this code. Without the drop, `git show <ref>:<path>`
    answers for whatever the environment names, and this check then writes those bytes into the
    unit's production file. Reading the wrong repository is a false verdict; writing it is data
    loss, which is why the whole list goes rather than the usual three.
    """
    return {k: v for k, v in os.environ.items() if k not in _REPO_LOCATING_GIT_VARS}


#: `_base_blob` could not answer at all - distinct from "the path did not exist at that ref".
class _BaseUnreadable(RuntimeError):
    """Git could not be asked what `rel` was at `ref`."""


def _base_blob(root: Path, ref: str, rel: str) -> bytes | None:
    """The bytes of `rel` at `ref`, or None when the path genuinely did not exist there.

    ABSENT AND UNREADABLE ARE DIFFERENT ANSWERS, and reading the second as the first is how
    this check came to DELETE a production file and then pass the unit. Every git failure -
    a workspace nested below the repository root, so `show` exits 128 with `path exists, but
    not <rel>`; a timeout; git missing - returned None, which the revert loop reads as "this
    file did not exist at base" and unlinks. The file's real base content would have kept the
    criterion green, so the deletion manufactured the very red the gate is looking for.

    Existence is therefore asked SEPARATELY, of `ls-tree`, and anything that is not a clean
    yes-or-no raises.
    """
    def _git(*args):
        try:
            return subprocess.run(["git", "-C", str(root), *args], capture_output=True,
                                  timeout=60, env=_git_env())
        except (OSError, subprocess.SubprocessError) as exc:
            raise _BaseUnreadable(outside_text.own("git could not be run: {exc}", exc=exc)) from exc

    listed = _git("ls-tree", "--name-only", "-z", ref, "--", rel)
    if listed.returncode != 0:
        raise _BaseUnreadable(
            outside_text.own(
                    "`git ls-tree {ref} -- {rel}` failed: {value}",
                    ref=ref,
                    rel=rel,
                    value=listed.stderr.decode('utf-8', 'replace').strip() or outside_text.own("no message")))
    if not listed.stdout.strip(b"\0").strip():
        return None  # a clean answer: the path is not in that tree
    shown = _git("show", f"{ref}:{rel}")
    if shown.returncode != 0:
        raise _BaseUnreadable(
            outside_text.own(
                    "`git show {ref}:{rel}` failed for a path `ls-tree` says exists: {value}",
                    ref=ref,
                    rel=rel,
                    value=shown.stderr.decode('utf-8', 'replace').strip() or outside_text.own("no message")))
    return shown.stdout


def _is_ancestor(root: Path, ref: str) -> bool:
    try:
        cp = subprocess.run(["git", "-C", str(root), "merge-base", "--is-ancestor", ref, "HEAD"],
                            capture_output=True, text=True, timeout=30, env=_git_env())
    except (OSError, subprocess.SubprocessError):
        return False
    return cp.returncode == 0


def _ref_exists(root: Path, ref: str) -> bool:
    try:
        cp = subprocess.run(["git", "-C", str(root), "rev-parse", "--verify", "--quiet",
                             f"{ref}^{{commit}}"], capture_output=True, text=True, timeout=30,
                            env=_git_env())
    except (OSError, subprocess.SubprocessError):
        return False
    return cp.returncode == 0


def _purge_pyc(root: Path, rels: list[str]) -> None:
    """Drop cached bytecode for every reverted file's directory.

    A same-length replacement can land inside one filesystem timestamp granule, and CPython
    then reuses the stale `.pyc` - this repository has recorded that false verdict twice, both
    times as a SURVIVED mutant that had never actually run. Delegated to `mutation._purge_bytecode`
    rather than re-implemented, imported here rather than at module scope because `mutation`
    imports this module back.
    """
    try:
        import mutation as _mut  # noqa: PLC0415 - deferred; mutation imports verify_ac back
    except ImportError:  # pragma: no cover - the skill always ships both
        return
    for rel in rels:
        try:
            _mut._purge_bytecode(root / rel)
        except OSError:
            continue


def _guard_signals(restore):
    """Restore the tree on a signal the interpreter CAN handle, then die as it would have.

    A `finally` covers an exception and covers nothing else. A review measured the gap: SIGINT
    restored (Python raises `KeyboardInterrupt`, so the `finally` ran) while **SIGTERM left the
    unit's production change reverted on disk** - and SIGTERM is what `kill`, a CI job timeout
    and a harness cancel all send. The criterion's promise is that a check which dies cannot
    leave the tree reverted, so the signals Python can intercept are intercepted.

    The default disposition is restored and the signal re-raised, so the process still dies the
    way its caller asked. `signal.signal` works only on the main thread; off it, this is a
    no-op and the `finally` remains the whole defence.
    """
    previous: dict = {}

    def handler(signum, _frame):
        restore()
        signal.signal(signum, previous.get(signum) or signal.SIG_DFL)
        os.kill(os.getpid(), signum)

    for sig in (signal.SIGTERM, signal.SIGINT, getattr(signal, "SIGHUP", None)):
        if sig is None:
            continue
        try:
            previous[sig] = signal.signal(sig, handler)
        except (ValueError, OSError, RuntimeError):
            continue  # not the main thread, or the platform has no such signal
    return previous


def _release_signals(previous: dict) -> None:
    """Hand every signal back to whoever owned it before the revert window opened."""
    for sig, prior in previous.items():
        try:
            signal.signal(sig, prior if prior is not None else signal.SIG_DFL)
        except (ValueError, OSError, RuntimeError):
            continue


#: Exits that say a runner never reached a verdict: it timed out. A shell's own 126 or 127 (the
#: command it names cannot be run or found) is a verdict: a revert that deletes a unit's script
#: makes the shell that runs it exit 127.
_NO_VERDICT_EXITS = (124,)


def _revert_state(res: VerifierResult) -> str:
    """`green`, `red` or `unmeasured` for one verifier run against the reverted tree.

    Red is the proof that the tests reach the change, so it is granted only to a runner that ran
    to a verdict and reported a failure: a non-zero exit from a parsed, permitted expression whose
    run was not empty. Every other result that is not a pass did not measure the change and is
    `unmeasured`: an expression that would not parse (`invalid`), one the trust boundary refused
    (`blocked`), a run of nothing (`vacuous`), a timeout (an exit in `_NO_VERDICT_EXITS`), and a
    clean exit that is still no pass, as when pytest skipped part of what it selected. Counted red, each passed a unit on a criterion that never measured it.
    """
    if res.ok:
        return "green"
    ran_red = (res.exit_code not in (0, *_NO_VERDICT_EXITS) and not res.vacuous
               and res.kind not in ("invalid", "blocked"))
    return "red" if ran_red else "unmeasured"


def revert_check(root, unit: str, base_ref: str | None = None, *,
                 timeout: int = 600, allow_shell: bool = True) -> dict:
    """Revert a unit's production files to `base_ref` and re-run ITS OWN verifiers.

    The question no other lane asks: if the change were removed, would this unit's tests
    notice? A unit can have every criterion green and every declared mutant recorded killed
    over a change no test reaches - because the tests rebuilt the thing under test in a
    fixture, or pinned a construct one step from the defect. A mutant applied to a call site
    dies against a test that never enters the function behind it, and the ledger records that
    as evidence. Measured on RUN-01M0CT8P: deleting BG0593's entire production change left all
    four of its criteria AND all 916 tests in its file green.

    GREEN AFTER THE REVERT IS THE REFUSAL. It is reported per criterion but decided per unit:
    one criterion going red proves the tests reach the change, and demanding it of every
    criterion refuses correct work (see `revert_exemptions`).

    Selector resolution is settled BEFORE the revert, against the intact tree. A criterion
    whose selector names nothing is a property of what the author wrote, not of the reverted
    state, and judging it afterwards would let a revert that breaks collection be read as
    evidence that the tests reached the change.

    The working tree is restored from a BYTE SNAPSHOT in a `finally`, never from HEAD: a
    `git checkout HEAD --` restore destroyed uncommitted work the first time this was built.
    """
    root = Path(root)
    found = sdlc_md.find_by_id(root, unit)
    if not found:
        return {"ok": False, "status": "error", "unit": unit, "criteria": [], "reverted": [],
                "errors": [outside_text.own("{unit}: no artefact with that id",
                                            unit=unit)]}
    path, _kind = found
    text = sdlc_md.read_text_safe(path)
    uid = sdlc_md.norm_id(unit)
    result: dict = {"ok": False, "status": "error", "unit": uid, "path": str(path),
                    "criteria": [], "reverted": [], "errors": [], "base": ""}

    base = str(base_ref or run_state.unit_base_ref(root, uid) or "").strip()
    if not base:
        result["errors"].append(
            outside_text.own(
                "{uid}: no base ref - no run's batch names it and it records no `Small-change` "
                "base. This check must not invent one: a ref nobody owns is the defect, not the "
                "fix. Record one with `small_change.py start --unit {uid}`, or name it with "
                "`--base <ref>`", uid=uid))
        return result
    if not _ref_exists(root, base):
        result["errors"].append(f"{uid}: base ref `{base}` does not resolve to a commit here")
        return result
    result["base"] = base

    targets = revert_targets(root, text)
    reported: list[str] = []
    if targets["unresolvable"]:
        reported.append(
            f"{uid}: `Affects` names production path(s) that are not a readable file here - "
            f"{', '.join(targets['unresolvable'])}. Reverting the subset that does resolve "
            f"would test a change nobody described")
    if not targets["production"]:
        reported.append(
            f"{uid}: `Affects` names no production file "
            f"({len(targets['tests'])} test file(s), {len(targets['docs'])} markdown). "
            f"Nothing to revert is not evidence that the tests reach anything, so this is "
            f"REPORTED rather than passed")
    if reported:
        result["status"] = "reported"
        result["errors"] = reported
        return result

    exempt = revert_exemptions(text)
    story_allow_shell = shell_allowed_for(text, root, allow_shell=allow_shell)
    criteria: list[dict] = []
    to_run: list[tuple] = []
    for block in criteria_blocks(text):
        ac = (block.ac_id or "").upper()
        expr = (block.verifier or "").strip()
        if ac in exempt:
            criteria.append({"ac": ac, "state": "exempt", "why": exempt[ac]})
        elif not expr:
            criteria.append({"ac": ac, "state": "unspecified"})
        elif _is_manual(expr):
            criteria.append({"ac": ac, "state": "manual", "verifier": expr})
        else:
            # Every line, settled here against the intact tree and run below against the
            # reverted one. Reading only the first let a second line that stays green without
            # the change go unseen, and refused a unit whose second line does reach it.
            lines = [{"verifier": v, "state": (
                "unresolved" if not refusal(text, v, root, allow_shell=story_allow_shell,
                                            allow_external=story_allow_shell)
                and selector_resolves(v, root) is False else "pending")}
                     for v in block.verifiers]
            entry = {"ac": ac, "verifier": expr, "lines": lines,
                     "state": ("unresolved" if all(ln["state"] == "unresolved" for ln in lines)
                               else "pending")}
            criteria.append(entry)
            if entry["state"] == "pending":
                to_run.append(entry)

    snapshot: dict = {}
    restored = False

    def restore() -> None:
        """Put every snapshotted file back exactly as it was - CONTENT AND MODE.

        The mode is not incidental. A file absent at the base ref is deleted and then recreated
        by `write_bytes`, which applies the process umask: an independent review measured a
        tracked `100755` script coming back `100644` after a SUCCESSFUL run, with the content
        hash identical and `git status` reporting it modified. Every executable file in this
        repository is a script named in some unit's `Affects`, so that is the common case
        rather than an edge one - and this repository's own `repo-writes` lane refuses a commit
        whose run modified a tracked file, so the check would have broken the commit it was
        meant to inform.
        """
        nonlocal restored
        if restored:
            return
        restored = True
        for rel_, (blob_, mode_) in snapshot.items():
            target = root / rel_
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(blob_)
            try:
                os.chmod(target, mode_)
            except OSError:
                pass
        _purge_pyc(root, targets["production"])

    previous = _guard_signals(restore)
    try:
        for rel in targets["production"]:
            st = (root / rel).stat()
            snapshot[rel] = ((root / rel).read_bytes(), stat.S_IMODE(st.st_mode))
        blobs: dict = {}
        for rel in targets["production"]:
            try:
                blobs[rel] = _base_blob(root, base, rel)
            except _BaseUnreadable as exc:
                result["status"] = "reported"
                result["errors"].append(
                    f"{uid}: could not read `{rel}` at {base} - {exc}. REPORTED rather than "
                    f"treated as absent: reading a git failure as `did not exist at base` "
                    f"deletes the file and manufactures the red this gate looks for")
                return result
        if all(blobs[rel] == snapshot[rel][0] for rel in blobs):
            # Nothing would be removed: the base holds these files byte for byte as they stand
            # (a run planned from HEAD, before the unit is committed). Every criterion would stay
            # green, and refusing the unit for a change that was never reverted is no verdict.
            result["status"] = "reported"
            result["errors"].append(
                f"{uid}: not judged - reverting {', '.join(blobs)} to {base} changes no byte, so "
                f"there is no change to remove. Name a base before the change with `--base <ref>`")
            return result
        for rel, blob in blobs.items():
            if blob is None:
                (root / rel).unlink()
            else:
                (root / rel).write_bytes(blob)
            result["reverted"].append(rel)
        _purge_pyc(root, targets["production"])
        for entry in to_run:
            runnable = [ln for ln in entry["lines"] if ln["state"] == "pending"]
            runs = run_lines([ln["verifier"] for ln in runnable],
                             lambda v: run_verifier(v, timeout, root,
                                                    allow_shell=story_allow_shell),
                             every=True)
            for ln, (_line, res) in zip(runnable, runs):
                ln["kind"] = res.kind
                ln["state"] = _revert_state(res)
            # One red line proves the criterion's tests reach the change, as one red criterion
            # does for the unit; a line that stays green is still named in `lines`.
            states = [ln["state"] for ln in runnable]
            entry["state"] = next(st for st in ("red", "green", "unmeasured") if st in states)
            entry["kind"] = runnable[states.index(entry["state"])]["kind"]
    finally:
        restore()
        _release_signals(previous)

    result["criteria"] = criteria
    result["unmeasured"] = [c["ac"] for c in criteria if c["state"] == "unmeasured"]
    counted = [c for c in criteria if c["state"] in ("red", "green")]
    green = [c["ac"] for c in counted if c["state"] == "green"]
    result["green"] = green
    result["red"] = [c["ac"] for c in counted if c["state"] == "red"]
    result["exempt"] = [c["ac"] for c in criteria if c["state"] == "exempt"]
    result["unresolved"] = [c["ac"] for c in criteria if c["state"] == "unresolved"]
    if counted and not result["red"]:
        result["status"] = "refused"
        result["errors"].append(
            f"{uid}: every measurable criterion stayed GREEN with "
            f"{', '.join(targets['production'])} reverted to {base} - "
            f"{', '.join(green)}. A test that passes without the change never reached it")
        return result
    if not counted:
        # An ABSENCE must not read as a pass - the same rule the empty-`Affects` branch above
        # enforces, one step further in. Nothing was measured here, and the reason is that the
        # selectors name nothing rather than that the criteria are exempt. Reported: a unit
        # whose every verifier is dead would otherwise come back green from the one check that
        # exists to ask whether its verifiers reach anything at all.
        # NOTHING WAS MEASURED, so there is nothing to pass. The empty-`Affects` branch above
        # already states the argument - an absence is not evidence that the tests reach
        # anything - and it applies here identically, including when every criterion is
        # EXEMPT: one self-authored `Revert-check-exempt` line listing every id would otherwise
        # turn the gate off for a whole unit and print PASSES. Reported (exit 3), never
        # REFUSED (exit 1): US0671 AC3's law is that a declared exemption must not refuse the
        # unit, and reporting that nothing could be measured is not a refusal.
        result["status"] = "reported"
        result["errors"].append(
            f"{uid}: nothing measurable - {len(result['exempt'])} exempt, "
            f"{len(result['unresolved'])} unresolvable selector(s), "
            f"{len(result['unmeasured'])} verifier(s) that reached no verdict. No criterion was "
            f"measured, so this is REPORTED rather than passed")
        return result
    result["ok"] = True
    result["status"] = "pass"
    return result


def cmd_revert_check(args: argparse.Namespace) -> int:
    res = revert_check(args.root, args.unit, args.base, timeout=args.timeout)
    if args.format == "json":
        print(json.dumps(res, indent=2))
    else:
        for line in res.get("errors", []):
            outside_text.tell("revert-check: {line}", line=line)
        for c in res.get("criteria", []):
            stacked = c.get("lines", []) if len(c.get("lines", [])) > 1 else []
            extra = (c.get("why") or (f"{len(stacked)} Verify lines" if stacked else "")
                     or c.get("verifier") or "")
            print(f"  {c['ac']:<6} {c['state']:<11} {extra}")
            for ln in stacked:
                print(f"  {'':<6}   {ln['state']:<11} {ln['verifier']}")
        if res.get("note"):
            outside_text.tell("revert-check: {note}", note=res['note'])
        if res.get("ok"):
            outside_text.tell(
                "revert-check: {unit} PASSES - {v2} criterion/criteria go red without the "
                "change",
                unit=res['unit'],
                v2=len(res.get('red', [])))
    if res["status"] == "reported":
        return 3
    return 0 if res["ok"] else 1


#: Verbs removed from the parser, each refused BY NAME. Kept out of the parser itself so neither
#: `--help` nor the derived command surface lists them.
RETIRED_VERBS = {
    "depth": "no `Verification depth` is derived any more",
    "depth-check": "no `Verification depth` is derived or checked any more",
    "testplan": "no `## Test Plan` is derived, probed or ruled on any more, because the "
                "criteria and their Verify selectors are the plan",
}


def _retired_verb(argv: list[str] | None) -> str | None:
    """The retired verb `argv` invokes, or None. Tokenised by argparse with the global `--root`
    declared, so `--root X depth` and `depth --root X` both resolve to the verb; a malformed
    line is left for the real parser to refuse."""
    pre = argparse.ArgumentParser(add_help=False, exit_on_error=False)
    pre.add_argument("--root")
    pre.add_argument("verb", nargs="?")
    try:
        known, _rest = pre.parse_known_args(sys.argv[1:] if argv is None else argv)
    except argparse.ArgumentError:
        return None
    return known.verb if known.verb in RETIRED_VERBS else None


def build_parser() -> argparse.ArgumentParser:
    """Construct the argparse parser for the run and report subcommands."""
    p = argparse.ArgumentParser(
        prog="verify_ac.py",
        description="Execute acceptance-criterion verifiers and update Verified state.",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="Run verifiers and update story files")
    r.add_argument("--dir", default="sdlc-studio/stories", help="Stories directory")
    # One selector at a time. The batch forms below verify a sprint's units in ONE process
    # instead of a whole-workspace run or one invocation per story.
    sel = r.add_mutually_exclusive_group()
    sel.add_argument("--story", "--file", dest="story",
                     help="Single story file - or a story ID (an id-shaped value that is "
                          "not a real path resolves under --dir)")
    sel.add_argument("--id", "--unit", dest="id",
                     help="Single story by id, e.g. US0001 (resolved under --dir); `--unit` is "
                          "an alias, as on `revert-check`")
    sel.add_argument("--ids", action="append", metavar="US0001,US0003",
                     help="Scope the run to these story ids (comma-separated, repeatable, "
                          "case-insensitive); an id with no story file is an error")
    sel.add_argument("--worklist", metavar="PATH",
                     help="Scope the run to the ids a worklist/tranche file names (markdown "
                          "bullets and `#` comment lines tolerated, repeats de-duplicated)")
    sel.add_argument("--from-run", dest="from_run", action="store_true",
                     help="Scope the run to the story units of the open run's approved "
                          "batch; refuses when no run is open")
    r.add_argument("--dry-run", action="store_true", help="Do not modify story files")
    r.add_argument("--fresh", action="store_true",
                   help="rebuild the report from this run only (default merges into it)")
    r.add_argument("--batch", action="store_true",
                   help="run jest once and resolve jest verifiers from the cached result")
    r.add_argument("--timeout", type=int, default=None,
                   help=f"Per-verifier timeout in seconds (default: ${VERIFY_TIMEOUT_ENV} when it "
                        f"holds a positive integer, else {DEFAULT_TIMEOUT})")
    r.add_argument("--coverage", action="store_true",
                   help="after the run, measure which of each unit's OWN added lines its OWN "
                        "verifiers executed, following child interpreters; exit 1 on any "
                        "uncovered line, refuse when the coverage module is absent")
    r.add_argument("--base", help="the base ref for --coverage when no run's approved batch "
                                  "names the unit (a closed run's ref is still that unit's)")
    r.add_argument("--no-shell", dest="no_shell", action="store_true",
                   help="block shell-backed verifiers (shell/eval/http); run only structured "
                        "DSL verbs - for CI over less-trusted content")
    r.add_argument("--allow-external", dest="allow_external", action="store_true",
                   help="run shell verifiers even on stories stamped `Provenance: external`, or "
                        "delivering a request so stamped or on no file (off by default - the trust boundary)")
    r.add_argument("--allow-shell-fallback", dest="allow_shell_fallback", action="store_true",
                   help="legacy: treat an unrecognised Verify line as a shell command "
                        "(off by default - unrecognised lines are invalid verifiers)")
    r.add_argument(
        "--report",
        default="sdlc-studio/.local/verify-report.json",
        help="Report output path",
    )
    r.add_argument(
        "--root", "--repo-root",
        dest="root",
        default=".",
        help="Repository root used as cwd for verifier commands (--repo-root is a legacy "
             "alias); binds the family-standard `root` dest so a global --root before the "
             "verb and the flag after it resolve to one root, never diverge",
    )
    r.set_defaults(func=cmd_run)

    cv = sub.add_parser("coverage", help="Coverage rulings: `rule` marks one uncovered added "
                                         "line equivalent, inside the artefact; `withdraw` "
                                         "retracts a ruling on the record")
    cv.add_argument("action", choices=["rule", "withdraw"])
    cv.add_argument("--id", required=True, help="the unit whose line is ruled")
    cv.add_argument("--fields-file", dest="fields_file", metavar="RULING.json",
                    help="THE RECOMMENDED PATH: a JSON object with file, line, reason and author, "
                         "read off disk (or stdin with `-`) so the reason never crosses a shell")
    cv.add_argument("--file", help="the Affects file, repo-relative")
    cv.add_argument("--line", type=int, help="the line number at its current bytes")
    cv.add_argument("--reason", help="why no test can execute it, or for `withdraw` why the "
                                     f"ruling no longer holds (at least "
                                     f"{COVERAGE_REASON_MIN} characters)")
    cv.add_argument("--author", default=None)
    cv.add_argument("--root", default=".")
    cv.set_defaults(func=cmd_coverage)
    st = sub.add_parser("stamps", help="Flag stamped-green ACs whose verifier selects nothing, "
                        "or whose `-k` carries an or-joined term that selects nothing. Terms "
                        "match collected node ids only: a term naming a marker reads as dead")
    st.add_argument("--root", default=".", help="Repo root --dir is resolved under")
    st.add_argument("--dir", default="sdlc-studio/stories", help="Stories directory")
    st.add_argument("--story", "--file", dest="story",
                    help="Single story or bug file, or its id (US0001, BG0001)")
    st.add_argument("--bugs", action="store_true",
                    help="also check sdlc-studio/bugs, which walk_stories does not reach")
    st.add_argument("--staged", action="store_true",
                    help="judge only the stamped selectors naming a STAGED test file, against "
                         "the index blob by AST - the pre-commit lane; a commit staging no test "
                         "file reads nothing")
    st.set_defaults(func=cmd_stamps)

    ln = sub.add_parser("lint", help="Advisory: flag non-DSL / mis-written Verify lines")
    ln.add_argument("--root", default=".", help="Repo root --dir is resolved under")
    ln.add_argument("--dir", default="sdlc-studio/stories", help="Stories directory")
    ln.add_argument("--story", "--file", dest="story", help="Single story file (overrides --dir)")
    ln.add_argument("--bugs", action="store_true",
                    help="scan sdlc-studio/bugs too, as `stamps --bugs` does")
    ln.set_defaults(func=cmd_lint)

    tc = sub.add_parser("ts-check", help="Validate a test-spec's AC Coverage Matrix")
    tc.add_argument("--spec", required=True, help="Path to the test-spec file")
    tc.add_argument("--verify-report", dest="verify_report",
                    help="cross-check the matrix against this verify-report.json")
    tc.add_argument("--format", choices=("text", "json"), default="text")
    tc.set_defaults(func=cmd_ts_check)

    et = sub.add_parser("epic-ts", help="Require an epic to have a ts-check-passing test-spec")
    et.add_argument("--epic", required=True, help="Epic id, e.g. EP0001")
    et.add_argument("--root", default=".")
    et.add_argument("--format", choices=("text", "json"), default="text")
    et.set_defaults(func=cmd_epic_ts)

    sc = sub.add_parser("scaffold-matrix",
                        help="Emit an epic's AC Coverage Matrix pre-filled (one row per AC)")
    sc.add_argument("--epic", required=True, help="Epic id, e.g. EP0001")
    sc.add_argument("--root", default=".")
    sc.add_argument("--out", help="Write the matrix here instead of stdout")
    sc.set_defaults(func=cmd_scaffold)

    cs = sub.add_parser("corpus-scan",
                        help="Count the three blind states across an artefact class")
    cs.add_argument("--kind", default="bugs", choices=("bugs", "stories", "change-requests"))
    cs.add_argument("--root", default=".")
    cs.set_defaults(func=cmd_corpus_scan)
    lc = sub.add_parser("lane-check",
                        help="Advisory: criteria whose verifiers never enter the shipped "
                             "entry point")
    lc.add_argument("--ids", help="scope to these unit ids (comma-separated)")
    lc.add_argument("--root", default=".")
    lc.set_defaults(func=cmd_lane_check)

    rc = sub.add_parser("revert-check",
                        help="Revert a unit's production files to the run's base ref and "
                             "re-run its own verifiers - green is the refusal")
    rc.add_argument("--unit", required=True)
    rc.add_argument("--base", help="base ref to revert to (default: the open run's)")
    rc.add_argument("--timeout", type=int, default=600)
    rc.add_argument("--format", choices=("text", "json"), default="text")
    rc.add_argument("--root", default=".")
    rc.set_defaults(func=cmd_revert_check)

    rep = sub.add_parser("report", help="Print the latest verification report")
    rep.add_argument(
        "--report",
        default="sdlc-studio/.local/verify-report.json",
        help="Report path",
    )
    rep.add_argument("--format", choices=("text", "json"), default="text")
    rep.set_defaults(func=cmd_report)

    sdlc_md.add_global_root(p)
    return p


def main(argv: list[str] | None = None) -> int:
    """Parse arguments and dispatch to the chosen subcommand."""
    retired = _retired_verb(argv)
    if retired:
        outside_text.tell(
            "error: `verify_ac.py {retired}` is retired - {value}; a unit's Verify selectors are "
            "its evidence. Nothing was written.",
            retired=retired,
            value=outside_text.trusted(RETIRED_VERBS[retired], "word"),
            to=sys.stderr)
        return 2
    parser = build_parser()
    args = parser.parse_args(argv)
    # Resolve the root ONCE and write it back, so every verb below anchors on the tree the
    # run belongs to, not on the cwd the run happened to start in. Per-verb resolution is
    # left in place; this makes the anchor true of a verb that forgets to ask.
    args.root = str(resolve_root(args))
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(outside_text.run(main))
