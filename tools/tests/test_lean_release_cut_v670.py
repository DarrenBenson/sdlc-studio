"""US1465: v6.7.0 is cut through the shipped release path.

Each check returns its problems and is run on a mutated copy it must refuse. Each stays true
after later releases, because `gate.py --release` runs every story's Verify at each cut: the
versions are read as at or above 6.7.0, the CHANGELOG range is bounded by the `## [6.6.3]`
heading, the install pins are held to the release package.json declares, and the known-issues
page is judged at the v6.7.0 tag once it exists, else in the working tree while package.json is
6.7.0. A copy without the tag whose package.json has moved past 6.7.0 skips that one check.

The helpers come from the 6.6.0 cut's module, as the 6.6.1 to 6.6.3 cuts' modules reuse them.

Run from the repo root:
    python3 -m pytest tools/tests/test_lean_release_cut_v670.py
"""
# test-census-subject: docs/known-issues.md
from __future__ import annotations

import importlib.util
import json
import re
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


#: The 6.6.0 cut's helpers, which read the repository, not the release they were written for.
v66 = _load("_cut_v670_v66", REPO / "tools" / "tests" / "test_lean_release_cut_v66.py")
v651, v65 = v66.v651, v66.v65
_core, _read, _flat, _git = v66._core, v66._read, v66._flat, v66._git
release, check_links = v66.release, v66.check_links

FLOOR = (6, 7, 0)
TAG = "v6.7.0"
NOTES = "docs/release-notes-v6.7.0.md"
PAGE = "docs/known-issues.md"
UPGRADE = "docs/existing-users.md"
RELEASES = "sdlc-studio/reports/releases.jsonl"
STAMP = "sdlc-studio/.version"
SPECS = ("sdlc-studio/prd.md", "sdlc-studio/trd.md", "sdlc-studio/tsd.md")
HEADING_670 = re.compile(r"^## \[6\.7\.0\] - \d{4}-\d{2}-\d{2}$", re.M)
HEADING_663 = re.compile(r"^## \[6\.6\.3\] - ", re.M)
NOTES_COUNT = re.compile(r"^\*\*v6\.7\.0 discloses (\d+) open defects: (\d+) Medium, (\d+) "
                         r"Low\.\*\*$", re.M)
VERSION_FIELD = re.compile(r"^(?:> )?\*\*Version:\*\* (\S+)", re.M)
#: A phrase from each of the 92 fragments the cut folds (the four v6.7 runs, and BG2074's Breaking
#: fragment), each found once in the 6.7.0 section and nowhere else in the CHANGELOG.
FOLDED = {
    "BG1945": '`sprint close --dry-run` now previews every failing chain step',
    "BG1971": 'The review-currency carve-out in `gate.py` no longer refuses a',
    "BG1974": "`lessons revalidate --close` no longer takes the Status bullet's",
    "BG1976": 'A status alias in `conventions.status_column` that names another recognised',
    "BG1980": 'BG1980:** `critic.py record` and `critic.py self-check record` refuse an',
    "BG1989": 'close no longer excuses a `Verified` change in a',
    "BG1991": '`review_prep.py` no longer reports a persona unused when a',
    "BG1993": 'A bug triaged from an Issue no longer reaches',
    "BG1995": 'A second `transition.py set --force` now replaces the whole',
    "BG1998": "The release gate's default per-verifier ceiling is 900 s,",
    "BG2000": 'BG2000: the review-currency carve-out reads two more prose shapes',
    "BG2009": 'A criterion heading with a parenthesised label before the',
    "BG2022": "The run report now counts a run's filed bugs",
    "BG2023": "A run report's Delivered table now says when a",
    "BG2024": "Every unit added to an open run's batch records",
    "BG2025": '`command_audit.py examples` now runs a skill-script example written in',
    "BG2026": "The PRD's `PATH` row now says that `command_audit.py examples`",
    "BG2027": "A story `refine` writes now names its persona's role",
    "BG2028": '`file_finding.py file`, `artifact.py new` and `artifact.py batch` now refuse',
    "BG2029": "A bug's reach given as a list item (a",
    "BG2030": "BG2030: the commands that only read a report's worklist",
    "BG2031": 'A cap REJECT whose carry failed (`critic.py record` raised',
    "BG2032": '`validate.py check` keeps judging a bug the current writer',
    "BG2036": 'The `lane land` pricing tests no longer flake on',
    "BG2037": '`sprint drive` and `sprint lane run` no longer start',
    "BG2038": '`reconcile fields` no longer projects a file value into',
    "BG2040": 'The triage scaffold check now reads v3 ids. A',
    "BG2044": '`validate.py check` reads the history behind a stripped bug',
    "BG2045": 'The repo-writes guard no longer reads a write under',
    "BG2046": '`sprint lane brief` now tells the builder the two',
    "BG2047": '`critic.py record` now reads a finding whose origin tag',
    "BG2048": 'The review-currency carve-out in `gate.py` no longer loses the',
    "BG2049": 'close no longer excuses a `Verified` change in code',
    "BG2050": 'The review-currency anchor is now dated in UTC whichever',
    "BG2051": 'BG0792 AC1 now states the 900 s gate-host verify',
    "BG2052": 'The lane-land per-verifier ceiling, `LANE_VERIFY_TIMEOUT` in sprint.py, is now',
    "BG2053": "The review-currency anchor's date helper in `gate.py` now says",
    "BG2054": '`sprint breakdown --worklist` on a `sprint-plan.json` that holds a',
    "BG2055": 'An `SDLC_VERIFY_TIMEOUT` override above the 900 s release-gate default',
    "BG2056": "BG2056: a lazy text line that ends an item's",
    "BG2057": 'BG2057: a non-1 numbered item under paragraph text opens',
    "BG2058": 'The carve-out reader in `gate.py` excuses no key line',
    "BG2059": 'The carry instruction a failed cap REJECT prints (`sprint',
    "BG2060": 'A unit reviewed while it was dropped from an',
    "BG2061": "BG1971's changelog text no longer sits in a fragment",
    "BG2062": '`sprint close --dry-run` no longer prints `dry run CLEAN`',
    "BG2063": 'A sprint report signed before the dollar cost lead',
    "BG2064": '`help/status.md` shows the layout `status.py dashboard` prints: the Visual',
    "BG2065": "`repo_map.py blast` names the import's own line for a",
    "BG2066": 'The committed `evidence-pack-6.6.3.md` now carries a line naming it',
    "BG2067": 'The US1252 annex-conformance test now fails when the pack',
    "BG2068": 'line in its own digest, whether or not its',
    "BG2069": 'The agent-instructions template now leaves headroom under its 5,000-character',
    "BG2070": 'The US1458 brief tests now pin what their docstrings',
    "BG2071": '`sprint cost --anatomy` leads each role row with its',
    "BG2072": "`sprint lane land` reads a builder's question file the",
    "BG2073": 'The re-plan refusal for a raised dollar ceiling names',
    "BG2074-breaking": '`cost.baseline_per_point` is retired: no code read it. The close',
    "BG2074": "The close's cost check no longer documents a baseline",
    "BG2075": 'The Review yield annex row for `yield_basis` now states',
    "BG2076": "`sprint lane land` clears a landed unit's in-flight marker,",
    "BG2077": '`critic.py record` now keeps a trailing-tag finding on its',
    "BG2078": "`gate.py`'s `_fenced_lines` now reads an empty list item ending",
    "BG2079": '`help/status.md` keeps the review-state fallback and stale detection under',
    "BG2080": 'The close no longer excuses a `Verified` change after',
    "BG2081": 'BG2081: a lone `=` line and a link-definition look-alike',
    "BG2090": 'BG2090: the blast radius note says when its repo',
    "BG2091": 'BG2091: the PRD and the sprint, status, repo-map and',
    "BG2092": 'BG2092: the TRD and TSD describe the v6.7 release.**',
    "US1251": 'The evidence pack groups its changes under one heading',
    "US1252": 'The release evidence pack is described in the versioned',
    "US1396": 'The sprint report now leads its cost with US',
    "US1397": "The close's cost check and the plan's cost budget",
    "US1398": '`loop_guard.py budget` judges a spend appetite declared in dollars',
    "US1399": "The report's dollars-per-point trend now marks where the cost",
    "US1448": "Lesson class LC-061 (a reviewer's in-scope pre-existing finding becomes",
    "US1449": '`status.py dashboard` prints the Visual Dashboard from the same',
    "US1450": "`status.py dashboard` now lists a closed run's signing step",
    "US1451": '`status.py pillars --format json` and `status.py hint --format json`',
    "US1452": '`status.py dashboard --brief` prints the one-line summary, byte-identical to',
    "US1453": '`status.py start` (`/sdlc-studio start`) prints one session-start digest: the',
    "US1454": '`status.py start` records its last run in `sdlc-studio/.local/start-last-run.json` (session',
    "US1455": "The agent-instructions template's start-here list is now one step:",
    "US1456": "A lane's builder and reviewer now hand back in",
    "US1457": '`repo_map.py blast --unit <id>` prints a blast-radius note for',
    "US1458": 'The lane brief and the review brief now open',
    "US1459": 'A builder can return QUESTION when it finds a',
    "US1460": '`sprint lane land` holds a unit whose builder returned',
    "US1461": 'The sprint reference now has an `Orchestrator setup` table',
    "US1462": "The retro's cost paragraph and `sprint cost --anatomy` lead",
    "US1463": 'A story review routes each non-blocking gap (US1463). Every',
    "US1464": "The run report's Review yield states the bugs the",
}
#: The notes' lead must state the release's headline before anything else.
LEAD = "one command starts a session, a run's cost is judged in US dollars"
#: What both the notes and the upgrade page's 6.7.0 section must say (AC2): the Breaking change
#: and its remedy, the one new config key and its flag, the session-start step and QUESTION.
BOTH_SAY = ("Breaking: `cost.baseline_per_point` is retired", "`migrate --apply` removes it",
            "New config key: `appetite.spend_usd`", "--appetite-spend-usd N",
            "`/sdlc-studio start`", "returns QUESTION holds its unit")
NOTES_SAY = (LEAD, "## Upgrading from 6.6.3", *BOTH_SAY, "No other config key is added or retired",
             "RPT0062", "RPT0063", "RPT0064", "RPT0065", "RPT0066", "RPT0067")
UPGRADE_SAYS = BOTH_SAY


def version_problems(package: dict, lock: dict, stamp: str) -> list[str]:
    """Why package.json, the lock's top and root-package versions and the stamp do not carry a
    release at or above 6.7.0."""
    version = package.get("version", "")
    problems = [] if _core(version) >= FLOOR else [f"package.json names {version}, below 6.7.0"]
    if lock.get("version") != version:
        problems.append("package-lock.json's top version is not package.json's")
    if (lock.get("packages") or {}).get("", {}).get("version") != version:
        problems.append("package-lock.json's root package is not package.json's")
    m = v651.SKILL_VERSION.search(stamp)
    if _core(m.group(1) if m else "") < FLOOR:
        problems.append(f"{STAMP} names a skill_version below 6.7.0")
    return problems


def section_problems(changelog: str, releases: str, pending: set[str]) -> list[str]:
    """Why the CHANGELOG's 6.7.0 section is not the cut's: no heading, no `## [6.6.3]` below it,
    `[Unreleased]` holding an entry, a folded phrase missing from the range or its fragment still
    pending, or the release record not written exactly once."""
    heading = HEADING_670.search(changelog)
    bound = HEADING_663.search(changelog, heading.end()) if heading else None
    if not bound:
        return ["the CHANGELOG has no `## [6.7.0]` section bounded by `## [6.6.3]`"]
    problems = []
    top = v651.UNRELEASED.search(changelog)
    nxt = changelog.find("\n## ", top.end()) if top else -1
    if not top or changelog[top.end():nxt].strip():
        problems.append("`[Unreleased]` is missing or holds an entry")
    body = _flat(changelog[heading.end():bound.start()])
    for unit, phrase in FOLDED.items():
        if _flat(phrase) not in body:
            problems.append(f"the 6.7.0 section does not carry {unit}'s fragment")
        if unit in pending:
            problems.append(f"changelog.d/{unit}.md is still pending")
    cut = [ln for ln in releases.splitlines() if ln.strip()
           and json.loads(ln).get("version") == "6.7.0"]
    if len(cut) != 1:
        problems.append(f"{RELEASES} holds {len(cut)} 6.7.0 records, not one")
    return problems


def notes_problems(notes: str, changelog: str) -> list[str]:
    """Why the 6.7.0 notes are not the cut's: not linking the 6.7.0 section, a lead not stating
    the release headline, a `NOTES_SAY` phrase missing, or not exactly one count line."""
    heading = HEADING_670.search(changelog)
    problems = []
    if not heading or check_links.slug(heading.group(0)[3:]) not in \
            v651.CHANGELOG_LINK.findall(notes):
        problems.append("the notes do not link the CHANGELOG's 6.7.0 section")
    if _flat(LEAD) not in _flat(notes.split("\n## ", 1)[0]):
        problems.append("the notes' lead does not state the release headline")
    problems += [f"the notes do not say {p!r}" for p in NOTES_SAY if _flat(p) not in _flat(notes)]
    if len(NOTES_COUNT.findall(notes)) != 1:
        problems.append("the notes do not carry exactly one v6.7.0 count line")
    return problems


def upgrade_problems(page: str) -> list[str]:
    """Why the upgrade page has no `From 6.6.3 to 6.7.0` section directly above the 6.6.3 one,
    or one leaving out an `UPGRADE_SAYS` phrase."""
    froms = re.findall(r"(?m)^### (From \S+ to \S+)\s*$", page)
    if "From 6.6.3 to 6.7.0" not in froms:
        return ["the upgrade page has no `From 6.6.3 to 6.7.0` section"]
    at = froms.index("From 6.6.3 to 6.7.0")
    problems = [] if froms[at + 1:at + 2] == ["From 6.6.2 to 6.6.3"] else \
        ["the 6.7.0 section is not directly above the 6.6.3 one"]
    start = page.index("### From 6.6.3 to 6.7.0")
    end = page.find("\n### ", start + 1)
    section = _flat(page[start:end if end != -1 else len(page)])
    return problems + [f"the 6.7.0 section does not say {p!r}" for p in UPGRADE_SAYS
                       if _flat(p) not in section]


def breaking_problems(changelog: str, notes: str, upgrade: str) -> list[str]:
    """Why a config key the 6.7.0 section's Breaking list retires is not stated as
    `Breaking: <key>` in both the notes' Upgrading section and the upgrade page's 6.7.0 section,
    read from the CHANGELOG itself so a Breaking entry no list here names is still judged."""
    heading = HEADING_670.search(changelog)
    bound = HEADING_663.search(changelog, heading.end()) if heading else None
    if not bound:
        return ["the CHANGELOG has no 6.7.0 section to read its Breaking list from"]
    sec = changelog[heading.end():bound.start()]
    pos = sec.find("### Breaking")
    block = sec[pos:sec.find("\n### ", pos + 1)] if pos != -1 else ""
    keys = re.findall(r"^- `([a-z_]+\.[a-z_.]+)` is retired", block, re.M)
    if not keys:
        return ["the 6.7.0 section's Breaking list names no retired key"]
    up = notes.find("## Upgrading from 6.6.3")
    notes_up = _flat(notes[up:notes.find("\n## ", up + 1)]) if up != -1 else ""
    start = upgrade.find("### From 6.6.3 to 6.7.0")
    page = _flat(upgrade[start:upgrade.find("\n### ", start + 1)]) if start != -1 else ""
    problems = []
    for key in keys:
        for name, text in (("the notes' Upgrading section", notes_up),
                           ("the upgrade page's 6.7.0 section", page)):
            if f"Breaking: `{key}`" not in text:
                problems.append(f"{name} does not state Breaking: `{key}`")
    return problems


def disclosure_problems(notes: str, page: str) -> list[str]:
    """Why the known-issues page does not carry one count line agreeing with the notes'."""
    counted, listed = NOTES_COUNT.findall(notes), v651.PAGE_COUNT.findall(page)
    if len(listed) != 1 or counted != listed:
        return [f"{PAGE} lists {listed}, the notes disclose {counted}"]
    return []


def cut_page() -> tuple[str | None, str]:
    """The known-issues page at the v6.7.0 tag, else the working tree's while package.json is
    6.7.0, else None with the reason."""
    if _git("rev-parse", "-q", "--verify", f"refs/tags/{TAG}^{{commit}}").returncode == 0:
        return _git("show", f"{TAG}:{PAGE}").stdout, f"the {TAG} tag"
    if _core(release()) > FLOOR:
        return None, f"the {TAG} tag is not in this copy and package.json is {release()}"
    return _read(PAGE), "the working tree"


def spec_problems(pages: dict[str, str]) -> list[str]:
    """Why a spec does not read 6.7.0: its Version field or Coverage baseline below 6.7.0, the
    PRD's inventory Baseline below it, or no revision row naming US1465."""
    problems = []
    for rel, text in pages.items():
        field = VERSION_FIELD.search(text)
        if _core(field.group(1) if field else "") < FLOOR:
            problems.append(f"{rel}'s Version is below 6.7.0")
        found = v65.COVERAGE.findall(text)
        if len(found) != 1 or _core(found[0][0]) < FLOOR:
            problems.append(f"{rel}'s Coverage reads {found}, not one at or above v6.7.0")
        if rel.endswith("prd.md"):
            base = v65.BASELINE_LINE.findall(text)
            if len(base) != 1 or _core(base[0][0]) < FLOOR:
                problems.append(f"{rel}'s inventory Baseline reads {base}")
        if not re.search(r"^\|[^\n]*\bUS1465\b", text, re.M):
            problems.append(f"{rel} has no revision row naming US1465")
    return problems


class ReleaseCutTests(unittest.TestCase):

    def test_every_version_home_and_the_section_name_670(self) -> None:
        """AC1. Mutants: package.json, the lock's root and the stamp at 6.6.3; the section
        unbounded; an entry in `[Unreleased]`; a folded phrase gone or pending; the record
        doubled."""
        package, lock = json.loads(_read("package.json")), json.loads(_read("package-lock.json"))
        stamp, releases = _read(STAMP), _read(RELEASES)
        changelog, pending = _read("CHANGELOG.md"), v651.pending_fragments()
        self.assertEqual([], version_problems(package, lock, stamp))
        self.assertEqual([], section_problems(changelog, releases, pending))

        self.assertIn("package.json names 6.6.3, below 6.7.0",
                      version_problems(dict(package, version="6.6.3"), lock, stamp))
        split = json.loads(json.dumps(lock))
        split["packages"][""]["version"] = "6.6.3"
        self.assertEqual(["package-lock.json's root package is not package.json's"],
                         version_problems(package, split, stamp))
        self.assertEqual([f"{STAMP} names a skill_version below 6.7.0"], version_problems(
            package, lock, v651.SKILL_VERSION.sub('skill_version: "6.6.3"', stamp)))

        self.assertEqual(["the CHANGELOG has no `## [6.7.0]` section bounded by `## [6.6.3]`"],
                         section_problems(HEADING_663.sub("## [6.6.3-x] - ", changelog),
                                          releases, pending))
        top = v651.UNRELEASED.search(changelog).group(0)
        self.assertEqual(["`[Unreleased]` is missing or holds an entry"], section_problems(
            changelog.replace(top, f"{top}\n\n- an entry", 1), releases, pending))
        start = HEADING_670.search(changelog).end()
        end = HEADING_663.search(changelog).start()
        for unit, phrase in FOLDED.items():
            with self.subTest(unit=unit):
                gone = changelog[:start] + "\n\n" + _flat(changelog[start:end]).replace(
                    _flat(phrase), "") + "\n\n" + changelog[end:]
                self.assertEqual([f"the 6.7.0 section does not carry {unit}'s fragment"],
                                 section_problems(gone, releases, pending))
                self.assertEqual([f"changelog.d/{unit}.md is still pending"],
                                 section_problems(changelog, releases, pending | {unit}))
        record = next(ln for ln in releases.splitlines() if '"version": "6.7.0"' in ln)
        self.assertEqual([f"{RELEASES} holds 2 6.7.0 records, not one"],
                         section_problems(changelog, f"{releases}{record}\n", pending))

    def test_the_notes_and_pins_name_670(self) -> None:
        """AC2. Mutants: an install pin at v6.6.3; the notes unlinked, their lead without the
        release headline, a phrase gone or the count doubled; the upgrade section missing,
        moved or leaving out a phrase it owes; the page's count disagreeing with the notes'."""
        version = release()
        self.assertGreaterEqual(_core(version), FLOOR)
        pages = {rel: _read(rel) for rel in v66.PIN_PAGES}
        notes, changelog, upgrade = _read(NOTES), _read("CHANGELOG.md"), _read(UPGRADE)
        self.assertEqual([], v65.pin_problems(pages, version))
        self.assertEqual([], notes_problems(notes, changelog))
        self.assertEqual([], upgrade_problems(upgrade))
        self.assertEqual([], breaking_problems(changelog, notes, upgrade))
        self.assertEqual(["the 6.7.0 section's Breaking list names no retired key"],
                         breaking_problems(changelog.replace("### Breaking", "### Removed", 1),
                                           notes, upgrade))
        key = "Breaking: `cost.baseline_per_point`"
        self.assertEqual(["the notes' Upgrading section does not state Breaking: "
                          "`cost.baseline_per_point`"],
                         breaking_problems(changelog, notes.replace(key, "Retired"), upgrade))
        self.assertEqual(["the upgrade page's 6.7.0 section does not state Breaking: "
                          "`cost.baseline_per_point`"],
                         breaking_problems(changelog, notes, upgrade.replace(key, "Retired")))

        ent = "docs/enterprise.md"
        self.assertIn(f"{ent} pins --version v6.6.3, not v{version}", v65.pin_problems(
            dict(pages, **{ent: pages[ent].replace(f"--version v{version}", "--version v6.6.3")}),
            version))
        self.assertIn("the notes do not link the CHANGELOG's 6.7.0 section",
                      notes_problems(notes.replace("#670---", "#unreleased-"), changelog))
        self.assertEqual(["the notes' lead does not state the release headline"], notes_problems(
            notes.replace("one command starts a session", "no command starts a session", 1) + f"\n{LEAD}\n",
            changelog))
        count = NOTES_COUNT.search(notes).group(0)
        for phrase in NOTES_SAY[1:]:
            with self.subTest(phrase=phrase):
                self.assertIn(_flat(phrase), _flat(notes))
                self.assertEqual([f"the notes do not say {phrase!r}"], notes_problems(
                    _flat(notes).replace(_flat(phrase), "") + f"\n{count}", changelog))
        self.assertEqual(["the notes do not carry exactly one v6.7.0 count line"],
                         notes_problems(notes.replace(count, f"{count}\n{count}"), changelog))

        self.assertEqual(["the upgrade page has no `From 6.6.3 to 6.7.0` section"],
                         upgrade_problems(upgrade.replace("From 6.6.3 to 6.7.0", "To 6.7.0")))
        start, end = upgrade.index("### From 6.6.3 to 6.7.0"), upgrade.index("### From 6.6.2 to 6.6.3")
        after = upgrade.index("### From 6.6.1 to 6.6.2")
        moved = upgrade[:start] + upgrade[end:after] + upgrade[start:end] + upgrade[after:]
        self.assertEqual(["the 6.7.0 section is not directly above the 6.6.3 one"],
                         upgrade_problems(moved))
        head = "### From 6.6.3 to 6.7.0\n"
        for phrase in UPGRADE_SAYS:
            with self.subTest(upgrade=phrase):
                section = _flat(upgrade[start + len(head):end])
                self.assertIn(_flat(phrase), section)
                cut = upgrade[:start] + head + "\n" + section.replace(_flat(phrase), "") + \
                    "\n\n" + upgrade[end:]
                self.assertEqual([f"the 6.7.0 section does not say {phrase!r}"],
                                 upgrade_problems(cut))

        page, how = cut_page()
        if page is None:
            self.skipTest(how)
        self.assertEqual([], disclosure_problems(notes, page), how)
        listed = v651.PAGE_COUNT.search(page).group(0)
        self.assertEqual(1, len(disclosure_problems(notes, page.replace(listed, "1 findings: "
                                                                        "0 Medium, 1 Low."))))

    def test_the_specs_read_670(self) -> None:
        """AC3. Mutants: each spec's Version and Coverage back at 6.6.3, the PRD's Baseline back
        at 6.6.3, and the US1465 row gone."""
        pages = {rel: _read(rel) for rel in SPECS}
        self.assertEqual([], spec_problems(pages))
        for rel, text in pages.items():
            with self.subTest(rel=rel):
                field = VERSION_FIELD.search(text).group(0)
                old = text.replace(field, re.sub(r"\S+$", "6.6.3", field), 1)
                self.assertEqual([f"{rel}'s Version is below 6.7.0"],
                                 spec_problems({rel: old}))
                cov = v65.COVERAGE.search(text)
                stale = text.replace(cov.group(0), cov.group(0).replace(cov.group(1), "6.6.3"))
                self.assertIn(f"{rel}'s Coverage reads [('6.6.3', '{cov.group(2)}')], not one at "
                              "or above v6.7.0", spec_problems({rel: stale}))
                self.assertEqual([f"{rel}'s Coverage reads {[cov.groups()] * 2}, not one at or "
                                  "above v6.7.0"], spec_problems({rel: f"{text}\n{cov.group(0)}"}))
                self.assertEqual([f"{rel} has no revision row naming US1465"],
                                 spec_problems({rel: text.replace("US1465", "US0000")}))
        # The baseline as it reads now, so a later cut's bump does not leave this mutant unapplied.
        prd = SPECS[0]
        base = v65.BASELINE_LINE.search(pages[prd])
        self.assertIn(f"{prd}'s inventory Baseline reads [('6.6.3', '{base.group(2)}')]",
                      spec_problems({prd: pages[prd].replace(
                          base.group(0), base.group(0).replace(f"v{base.group(1)}", "v6.6.3"))}))


if __name__ == "__main__":
    unittest.main()
