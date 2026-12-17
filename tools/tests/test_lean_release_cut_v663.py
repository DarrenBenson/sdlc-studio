"""US1447: v6.6.3 is cut through the shipped release path.

Each check returns its problems and is run on a mutated copy it must refuse. Each stays true
after later releases, because `gate.py --release` runs every story's Verify at each cut: the
versions are read as at or above 6.6.3, the CHANGELOG range is bounded by the `## [6.6.2]`
heading, the install pins are held to the release package.json declares, and the known-issues
page is judged at the v6.6.3 tag once it exists, else in the working tree while package.json is
6.6.3. A copy without the tag whose package.json has moved past 6.6.3 skips that one check.

The helpers come from the 6.6.0 cut's module, as the 6.6.1 and 6.6.2 cuts' modules reuse them.

Run from the repo root:
    python3 -m pytest tools/tests/test_lean_release_cut_v663.py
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
v66 = _load("_cut_v663_v66", REPO / "tools" / "tests" / "test_lean_release_cut_v66.py")
v651, v65 = v66.v651, v66.v65
_core, _read, _flat, _git = v66._core, v66._read, v66._flat, v66._git
release, check_links = v66.release, v66.check_links

FLOOR = (6, 6, 3)
TAG = "v6.6.3"
NOTES = "docs/release-notes-v6.6.3.md"
PAGE = "docs/known-issues.md"
UPGRADE = "docs/existing-users.md"
RELEASES = "sdlc-studio/reports/releases.jsonl"
STAMP = "sdlc-studio/.version"
SPECS = ("sdlc-studio/prd.md", "sdlc-studio/trd.md", "sdlc-studio/tsd.md")
HEADING_663 = re.compile(r"^## \[6\.6\.3\] - \d{4}-\d{2}-\d{2}$", re.M)
HEADING_662 = re.compile(r"^## \[6\.6\.2\] - ", re.M)
NOTES_COUNT = re.compile(r"^\*\*v6\.6\.3 discloses (\d+) open defects: (\d+) Medium, (\d+) "
                         r"Low\.\*\*$", re.M)
VERSION_FIELD = re.compile(r"^(?:> )?\*\*Version:\*\* (\S+)", re.M)
#: A phrase from each unit since v6.6.2 (RUN-01M9T50K, CR0787, its fixes BG2012 to BG2014, and BG2017), whose fragments
#: the cut folds and which must sit in the 6.6.3 range.
FOLDED = {
    "US1446": "write the invariant as the first criterion, `AC1 (invariant)`",
    "US1440": "whose `## Reach` section is missing, holds a",
    "US1441": "and write `> **Origin:** <origin> (<source>)`",
    "US1442": "quotes its `## Reach` section verbatim",
    "US1443": "refuses a report that hands over only Low items",
    "US1444": "A marked example is reported as skipped with its reason and never run",
    "US1445": "The bug, review and sprint pages now describe whole-defect scope",
    "BG2002": "The PRD's Environment Variables table now has a row for `PATH`",
    "BG2003": "The write sweep in the confinement tests now lists",
    "BG2010": "That REJECT passes the qa seat as an APPROVE does",
    "BG2012": "The evidence annex now lists `handover_split`",
    "BG2013": "The bug reach rule in `validate.py check` no longer starts on a calendar date",
    "BG2014": "A passing run of the filer tests no longer prints",
    "BG2017": "The sprint help's stop-rule paragraph now says that a top-risk-class bug",
}
#: The notes' lead must state the release's headline before anything else.
LEAD = "a bug fix is scoped to the whole defect it names"
#: What both the notes and the upgrade page's 6.6.3 section must say (AC2): the three filing
#: flags and the origin's source, the three validate rules, the shape they key on and the bugs they
#: leave alone, the finding that no longer blocks, and the flag that plans a report's Low items.
BOTH_SAY = ("`--reach`", "`--invariant`", "`--origin-source`", "`bug-reach`", "`bug-invariant`",
            "`bug-origin`", "filed before the upgrade", "keys on a bug's shape, not its date",
            "`conformance.adopt_after`", "`[pre-existing]`", "`--include-low`")
NOTES_SAY = (LEAD, "## Upgrading from 6.6.2", *BOTH_SAY, "`command_audit.py examples`",
             "RUN-01M9T50K", "RPT0060", "RPT0061")
UPGRADE_SAYS = BOTH_SAY


def version_problems(package: dict, lock: dict, stamp: str) -> list[str]:
    """Why package.json, the lock's top and root-package versions and the stamp do not carry a
    release at or above 6.6.3."""
    version = package.get("version", "")
    problems = [] if _core(version) >= FLOOR else [f"package.json names {version}, below 6.6.3"]
    if lock.get("version") != version:
        problems.append("package-lock.json's top version is not package.json's")
    if (lock.get("packages") or {}).get("", {}).get("version") != version:
        problems.append("package-lock.json's root package is not package.json's")
    m = v651.SKILL_VERSION.search(stamp)
    if _core(m.group(1) if m else "") < FLOOR:
        problems.append(f"{STAMP} names a skill_version below 6.6.3")
    return problems


def section_problems(changelog: str, releases: str, pending: set[str]) -> list[str]:
    """Why the CHANGELOG's 6.6.3 section is not the cut's: no heading, no `## [6.6.2]` below it,
    `[Unreleased]` holding an entry, a folded phrase missing from the range or its fragment still
    pending, or the release record not written exactly once."""
    heading = HEADING_663.search(changelog)
    bound = HEADING_662.search(changelog, heading.end()) if heading else None
    if not bound:
        return ["the CHANGELOG has no `## [6.6.3]` section bounded by `## [6.6.2]`"]
    problems = []
    top = v651.UNRELEASED.search(changelog)
    nxt = changelog.find("\n## ", top.end()) if top else -1
    if not top or changelog[top.end():nxt].strip():
        problems.append("`[Unreleased]` is missing or holds an entry")
    body = _flat(changelog[heading.end():bound.start()])
    for unit, phrase in FOLDED.items():
        if _flat(phrase) not in body:
            problems.append(f"the 6.6.3 section does not carry {unit}'s fragment")
        if unit in pending:
            problems.append(f"changelog.d/{unit}.md is still pending")
    cut = [ln for ln in releases.splitlines() if ln.strip()
           and json.loads(ln).get("version") == "6.6.3"]
    if len(cut) != 1:
        problems.append(f"{RELEASES} holds {len(cut)} 6.6.3 records, not one")
    return problems


def notes_problems(notes: str, changelog: str) -> list[str]:
    """Why the 6.6.3 notes are not the cut's: not linking the 6.6.3 section, a lead not stating
    the whole-defect scope, a `NOTES_SAY` phrase missing, or not exactly one count line."""
    heading = HEADING_663.search(changelog)
    problems = []
    if not heading or check_links.slug(heading.group(0)[3:]) not in \
            v651.CHANGELOG_LINK.findall(notes):
        problems.append("the notes do not link the CHANGELOG's 6.6.3 section")
    if _flat(LEAD) not in _flat(notes.split("\n## ", 1)[0]):
        problems.append("the notes' lead does not state the whole-defect scope")
    problems += [f"the notes do not say {p!r}" for p in NOTES_SAY if _flat(p) not in _flat(notes)]
    if len(NOTES_COUNT.findall(notes)) != 1:
        problems.append("the notes do not carry exactly one v6.6.3 count line")
    return problems


def upgrade_problems(page: str) -> list[str]:
    """Why the upgrade page has no `From 6.6.2 to 6.6.3` section directly above the 6.6.2 one,
    or one leaving out an `UPGRADE_SAYS` phrase."""
    froms = re.findall(r"(?m)^### (From \S+ to \S+)\s*$", page)
    if "From 6.6.2 to 6.6.3" not in froms:
        return ["the upgrade page has no `From 6.6.2 to 6.6.3` section"]
    at = froms.index("From 6.6.2 to 6.6.3")
    problems = [] if froms[at + 1:at + 2] == ["From 6.6.1 to 6.6.2"] else \
        ["the 6.6.3 section is not directly above the 6.6.2 one"]
    start = page.index("### From 6.6.2 to 6.6.3")
    end = page.find("\n### ", start + 1)
    section = _flat(page[start:end if end != -1 else len(page)])
    return problems + [f"the 6.6.3 section does not say {p!r}" for p in UPGRADE_SAYS
                       if _flat(p) not in section]


def disclosure_problems(notes: str, page: str) -> list[str]:
    """Why the known-issues page does not carry one count line agreeing with the notes'."""
    counted, listed = NOTES_COUNT.findall(notes), v651.PAGE_COUNT.findall(page)
    if len(listed) != 1 or counted != listed:
        return [f"{PAGE} lists {listed}, the notes disclose {counted}"]
    return []


def cut_page() -> tuple[str | None, str]:
    """The known-issues page at the v6.6.3 tag, else the working tree's while package.json is
    6.6.3, else None with the reason."""
    if _git("rev-parse", "-q", "--verify", f"refs/tags/{TAG}^{{commit}}").returncode == 0:
        return _git("show", f"{TAG}:{PAGE}").stdout, f"the {TAG} tag"
    if _core(release()) > FLOOR:
        return None, f"the {TAG} tag is not in this copy and package.json is {release()}"
    return _read(PAGE), "the working tree"


def spec_problems(pages: dict[str, str]) -> list[str]:
    """Why a spec does not read 6.6.3: its Version field or Coverage baseline below 6.6.3, the
    PRD's inventory Baseline below it, or no revision row naming US1447."""
    problems = []
    for rel, text in pages.items():
        field = VERSION_FIELD.search(text)
        if _core(field.group(1) if field else "") < FLOOR:
            problems.append(f"{rel}'s Version is below 6.6.3")
        found = v65.COVERAGE.findall(text)
        if len(found) != 1 or _core(found[0][0]) < FLOOR:
            problems.append(f"{rel}'s Coverage reads {found}, not one at or above v6.6.3")
        if rel.endswith("prd.md"):
            base = v65.BASELINE_LINE.findall(text)
            if len(base) != 1 or _core(base[0][0]) < FLOOR:
                problems.append(f"{rel}'s inventory Baseline reads {base}")
        if not re.search(r"^\|[^\n]*\bUS1447\b", text, re.M):
            problems.append(f"{rel} has no revision row naming US1447")
    return problems


class ReleaseCutTests(unittest.TestCase):

    def test_every_version_home_and_the_section_name_663(self) -> None:
        """AC1. Mutants: package.json, the lock's root and the stamp at 6.6.2; the section
        unbounded; an entry in `[Unreleased]`; a folded phrase gone or pending; the record
        doubled."""
        package, lock = json.loads(_read("package.json")), json.loads(_read("package-lock.json"))
        stamp, releases = _read(STAMP), _read(RELEASES)
        changelog, pending = _read("CHANGELOG.md"), v651.pending_fragments()
        self.assertEqual([], version_problems(package, lock, stamp))
        self.assertEqual([], section_problems(changelog, releases, pending))

        self.assertIn("package.json names 6.6.2, below 6.6.3",
                      version_problems(dict(package, version="6.6.2"), lock, stamp))
        split = json.loads(json.dumps(lock))
        split["packages"][""]["version"] = "6.6.2"
        self.assertEqual(["package-lock.json's root package is not package.json's"],
                         version_problems(package, split, stamp))
        self.assertEqual([f"{STAMP} names a skill_version below 6.6.3"], version_problems(
            package, lock, v651.SKILL_VERSION.sub('skill_version: "6.6.2"', stamp)))

        self.assertEqual(["the CHANGELOG has no `## [6.6.3]` section bounded by `## [6.6.2]`"],
                         section_problems(HEADING_662.sub("## [6.6.2-x] - ", changelog),
                                          releases, pending))
        top = v651.UNRELEASED.search(changelog).group(0)
        self.assertEqual(["`[Unreleased]` is missing or holds an entry"], section_problems(
            changelog.replace(top, f"{top}\n\n- an entry", 1), releases, pending))
        start = HEADING_663.search(changelog).end()
        end = HEADING_662.search(changelog).start()
        for unit, phrase in FOLDED.items():
            with self.subTest(unit=unit):
                gone = changelog[:start] + "\n\n" + _flat(changelog[start:end]).replace(
                    _flat(phrase), "") + "\n\n" + changelog[end:]
                self.assertEqual([f"the 6.6.3 section does not carry {unit}'s fragment"],
                                 section_problems(gone, releases, pending))
                self.assertEqual([f"changelog.d/{unit}.md is still pending"],
                                 section_problems(changelog, releases, pending | {unit}))
        record = next(ln for ln in releases.splitlines() if '"version": "6.6.3"' in ln)
        self.assertEqual([f"{RELEASES} holds 2 6.6.3 records, not one"],
                         section_problems(changelog, f"{releases}{record}\n", pending))

    def test_the_notes_and_pins_name_663(self) -> None:
        """AC2. Mutants: an install pin at v6.6.2; the notes unlinked, their lead without the
        whole-defect scope, a phrase gone or the count doubled; the upgrade section missing,
        moved or leaving out a phrase it owes; the page's count disagreeing with the notes'."""
        version = release()
        self.assertGreaterEqual(_core(version), FLOOR)
        pages = {rel: _read(rel) for rel in v66.PIN_PAGES}
        notes, changelog, upgrade = _read(NOTES), _read("CHANGELOG.md"), _read(UPGRADE)
        self.assertEqual([], v65.pin_problems(pages, version))
        self.assertEqual([], notes_problems(notes, changelog))
        self.assertEqual([], upgrade_problems(upgrade))

        ent = "docs/enterprise.md"
        self.assertIn(f"{ent} pins --version v6.6.2, not v{version}", v65.pin_problems(
            dict(pages, **{ent: pages[ent].replace(f"--version v{version}", "--version v6.6.2")}),
            version))
        self.assertIn("the notes do not link the CHANGELOG's 6.6.3 section",
                      notes_problems(notes.replace("#663---", "#unreleased-"), changelog))
        self.assertEqual(["the notes' lead does not state the whole-defect scope"], notes_problems(
            notes.replace("a bug fix is scoped", "a bug fix is not scoped", 1) + f"\n{LEAD}\n",
            changelog))
        count = NOTES_COUNT.search(notes).group(0)
        for phrase in NOTES_SAY[1:]:
            with self.subTest(phrase=phrase):
                self.assertIn(_flat(phrase), _flat(notes))
                self.assertEqual([f"the notes do not say {phrase!r}"], notes_problems(
                    _flat(notes).replace(_flat(phrase), "") + f"\n{count}", changelog))
        self.assertEqual(["the notes do not carry exactly one v6.6.3 count line"],
                         notes_problems(notes.replace(count, f"{count}\n{count}"), changelog))

        self.assertEqual(["the upgrade page has no `From 6.6.2 to 6.6.3` section"],
                         upgrade_problems(upgrade.replace("From 6.6.2 to 6.6.3", "To 6.6.3")))
        start, end = upgrade.index("### From 6.6.2 to 6.6.3"), upgrade.index("### From 6.6.1 to 6.6.2")
        after = upgrade.index("### From 6.6.0 to 6.6.1")
        moved = upgrade[:start] + upgrade[end:after] + upgrade[start:end] + upgrade[after:]
        self.assertEqual(["the 6.6.3 section is not directly above the 6.6.2 one"],
                         upgrade_problems(moved))
        head = "### From 6.6.2 to 6.6.3\n"
        for phrase in UPGRADE_SAYS:
            with self.subTest(upgrade=phrase):
                section = _flat(upgrade[start + len(head):end])
                self.assertIn(_flat(phrase), section)
                cut = upgrade[:start] + head + "\n" + section.replace(_flat(phrase), "") + \
                    "\n\n" + upgrade[end:]
                self.assertEqual([f"the 6.6.3 section does not say {phrase!r}"],
                                 upgrade_problems(cut))

        page, how = cut_page()
        if page is None:
            self.skipTest(how)
        self.assertEqual([], disclosure_problems(notes, page), how)
        listed = v651.PAGE_COUNT.search(page).group(0)
        self.assertEqual(1, len(disclosure_problems(notes, page.replace(listed, "1 findings: "
                                                                        "0 Medium, 1 Low."))))

    def test_the_specs_read_663(self) -> None:
        """AC3. Mutants: each spec's Version and Coverage back at 6.6.2, the PRD's Baseline back
        at 6.6.2, and the US1447 row gone."""
        pages = {rel: _read(rel) for rel in SPECS}
        self.assertEqual([], spec_problems(pages))
        for rel, text in pages.items():
            with self.subTest(rel=rel):
                field = VERSION_FIELD.search(text).group(0)
                old = text.replace(field, re.sub(r"\S+$", "6.6.2", field), 1)
                self.assertEqual([f"{rel}'s Version is below 6.6.3"],
                                 spec_problems({rel: old}))
                cov = v65.COVERAGE.search(text)
                stale = text.replace(cov.group(0), cov.group(0).replace(cov.group(1), "6.6.2"))
                self.assertIn(f"{rel}'s Coverage reads [('6.6.2', '{cov.group(2)}')], not one at "
                              "or above v6.6.3", spec_problems({rel: stale}))
                self.assertEqual([f"{rel} has no revision row naming US1447"],
                                 spec_problems({rel: text.replace("US1447", "US0000")}))
        # The baseline as it reads now, so a later cut's bump does not leave this mutant unapplied.
        prd = SPECS[0]
        base = v65.BASELINE_LINE.search(pages[prd])
        self.assertIn(f"{prd}'s inventory Baseline reads [('6.6.2', '{base.group(2)}')]",
                      spec_problems({prd: pages[prd].replace(
                          base.group(0), base.group(0).replace(f"v{base.group(1)}", "v6.6.2"))}))


if __name__ == "__main__":
    unittest.main()
