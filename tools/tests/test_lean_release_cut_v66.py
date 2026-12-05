"""US1375: v6.6.0 is cut through the shipped release path.

Every check returns its problems and is run on mutated copies, which it must refuse. Each stays
true after later releases, because `gate.py --release` runs every story's Verify at each cut:
the versions are read as at or above 6.6.0, the CHANGELOG range is bounded by the `## [6.5.1]`
heading, the install pins are held to the release package.json declares, the ADRs are held to
their place in the sequence rather than to being the last, and the known-issues page is judged
at the v6.6.0 tag once it exists, else in the working tree while package.json is 6.6.0. A copy
without the tag whose package.json has moved past 6.6.0 skips that one check, naming why.

The upgrade advice is held to the shipped defaults and the code that reads them, because the
6.5.1 cut's one BLOCKING finding was an upgrade instruction the shipped settings contradicted.

Run from the repo root:
    python3 -m pytest tools/tests/test_lean_release_cut_v66.py
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPTS = REPO / ".claude" / "skills" / "sdlc-studio" / "scripts"
CHANGELOG = REPO / "CHANGELOG.md"
NOTES = "docs/release-notes-v6.6.0.md"
PAGE = "docs/known-issues.md"
UPGRADE = "docs/existing-users.md"
RELEASES = "sdlc-studio/reports/releases.jsonl"
STAMP = "sdlc-studio/.version"
TRD = "sdlc-studio/trd.md"
DECISIONS = "sdlc-studio/decisions.md"
TAG = "v6.6.0"
FLOOR = (6, 6, 0)
PIN_PAGES = ("README.md", "docs/INSTALL.md", "docs/enterprise.md")


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


#: The 6.5.1 cut's helpers, which read the repository, not the release they were written for.
v651 = _load("_cut_v66_v651", REPO / "tools" / "tests" / "test_lean_release_cut_v651.py")
v65 = v651.v65
check_links = v651.check_links
_core, _read, _flat, _git, accepted = v651._core, v651._read, v651._flat, v651._git, v651.accepted
sys.path.insert(0, str(SCRIPTS))
import config  # noqa: E402
from lib import cost_anatomy, lanes  # noqa: E402

#: Each unit of RUN-01M8SNP2 whose fragment the cut folds, with a phrase its fragment carries.
FOLDED = {
    "US1366": "states the self-check's claim-surface rules for the unit",
    "US1367": "no longer leaves a self-check record's change unannounced at the root",
    "US1368": "now refuse a flag-passed `--title`, `--summary`, `--steps`",
    "US1369": "now waits for, or names, a push gate holding the gate host",
    "US1370": "commits a light re-review answering a full REJECT without a conformance refusal",
    "US1371": "now counts an agent as a reviewer when its own transcript records a review",
    "US1372": "`routing.roles` maps the `builder`, `repair` and `reviewer` roles to a tier",
    "US1373": "A lane resumes an agent only while its prompt cache is likely warm",
    "US1374": "Past `sprint.orchestrator_context_budget` (150000 tokens by default)",
    "BG1801": "Two drive-wave tests no longer fail when the machine is loaded (BG1801)",
    "BG1802": "The selection-speed test bounds the selector's CPU time",
    "BG1803": "Three suite tests no longer hold time limits sized for an idle machine (BG1803)",
    "BG1804": "The 6.6 notes and `reference-scripts-create.md` now name the fields",
}
#: Findings filed during the run, which the disclosure page must list by id. BG1805, BG1807 and
#: BG1808 are Fixed and BG1809 leaves the page once it is, so none is named (BG1809).
FILED_IN_RUN: tuple[str, ...] = ()
#: What the notes must say (AC2): the cost per point, each cut by its unit, and the upgrade path.
NOTES_SAY = ("## What changed for your project's cost per point", "CR0760", "CR0761",
             "A land is refused at most once per cause", "US1366", "US1367", "US1368",
             "The spend is shown by role and model", "US1371", "named unpriced",
             "excludes them",
             "A land waits for a push gate holding the gate host", "US1369",
             "A light re-review is counted against the REJECT its own commit records", "US1370",
             "`routing.roles`", "US1372", "US1373", "US1374", "D0676", "D0677",
             "`routing.cache_minutes: {repair: 5}`",
             "`sprint.orchestrator_context_budget`", "does not turn the handover off",
             "## Upgrading from 6.5.1", "ADR-018", "ADR-019", "D0678 to D0682")
#: What the upgrade page's 6.6.0 section must tell an upgrading project.
UPGRADE_SAYS = ("`routing.roles` ships empty", "`routing.cache_minutes: {repair: 5}`", "`sprint.orchestrator_context_budget`", "does not turn it off",
                "`--fields-file`", "US1369", "US1370", "`--cannot-restart WHY`")
#: Each ADR this cut adds: its number, the decisions its Status cites, and what its Decision says.
ADRS = {
    "018": (("D0676",),
            ("`routing.roles`", "`builder`, `repair` and `reviewer`", "`routing.models`",
             "inherits the session's model", "`routing.roles.reviewer_below_builder`",
             "The shipped default is empty", "rolled back")),
    "019": (("D0677",),
            ("`routing.cache_minutes`", "fresh agent", "`sprint.orchestrator_context_budget`",
             "never a vendor's model id", "The reviewer keeps the five-minute cache")),
}
ADR_PARTS = v651.ADR_PARTS

CHANGELOG_LINK = v651.CHANGELOG_LINK
HEADING_660 = re.compile(r"^## \[6\.6\.0\] - \d{4}-\d{2}-\d{2}$", re.M)
HEADING_651 = re.compile(r"^## \[6\.5\.1\] - ", re.M)
UNRELEASED = v651.UNRELEASED
SKILL_VERSION = v651.SKILL_VERSION
NOTES_COUNT = re.compile(r"^\*\*v6\.6\.0 discloses (\d+) open defects: (\d+) Medium, (\d+) "
                         r"Low\.\*\*$", re.M)
PAGE_COUNT = v651.PAGE_COUNT
ADR_HEADING = v651.ADR_HEADING


def release() -> str:
    """The release package.json declares."""
    return json.loads(_read("package.json"))["version"]


def version_problems(package: dict, lock: dict, stamp: str) -> list[str]:
    """Why package.json, package-lock.json and the project stamp do not carry the release: the
    package below 6.6.0, the lock's top or root-package version not the package's, or the
    stamp's skill_version below 6.6.0."""
    problems = []
    version = package.get("version", "")
    if _core(version) < FLOOR:
        problems.append(f"package.json names {version or 'no version'}, below 6.6.0")
    top = lock.get("version")
    if top != version:
        problems.append(f"package-lock.json's top version is {top}, not package.json's {version}")
    root = (lock.get("packages") or {}).get("", {}).get("version")
    if root != version:
        problems.append(f"package-lock.json's root package is {root}, not package.json's "
                        f"{version}")
    m = SKILL_VERSION.search(stamp)
    stamped = m.group(1) if m else ""
    if _core(stamped) < FLOOR:
        problems.append(f"{STAMP} names skill_version {stamped or 'none'}, below 6.6.0")
    return problems


def section_problems(changelog: str, releases: str, pending: set[str]) -> list[str]:
    """Why the CHANGELOG's 6.6.0 section is not the cut's: no `## [6.6.0] - <date>` heading, no
    `## [6.5.1]` heading below it to bound it, `[Unreleased]` holding an entry, a folded unit's
    phrase missing from the range or its fragment still pending (`pending` holds the stems of
    `changelog.d/`), or the release record the cut appends not written exactly once."""
    heading = HEADING_660.search(changelog)
    if not heading:
        return ["the CHANGELOG has no `## [6.6.0] - <date>` heading"]
    bound = HEADING_651.search(changelog, heading.end())
    if not bound:
        return ["the CHANGELOG has no `## [6.5.1]` heading below the 6.6.0 one"]
    problems = []
    top = UNRELEASED.search(changelog)
    if not top:
        problems.append("the CHANGELOG has no `## [Unreleased]` heading")
    else:
        nxt = changelog.find("\n## ", top.end())
        if changelog[top.end():nxt if nxt != -1 else len(changelog)].strip():
            problems.append("`[Unreleased]` holds an entry")
    body = _flat(changelog[heading.end():bound.start()])
    for unit, phrase in FOLDED.items():
        if _flat(phrase) not in body:
            problems.append(f"the 6.6.0 section does not carry {unit}'s fragment")
        if unit in pending:
            problems.append(f"changelog.d/{unit}.md is still pending")
    records = [json.loads(line) for line in releases.splitlines() if line.strip()]
    cut = [r for r in records if r.get("version") == "6.6.0"]
    if len(cut) != 1:
        problems.append(f"{RELEASES} holds {len(cut)} 6.6.0 records, not one")
    return problems


def notes_problems(notes: str, changelog: str) -> list[str]:
    """Why the 6.6.0 notes are not the cut's: not linking the CHANGELOG's `## [6.6.0]` section,
    still linking `[Unreleased]`, leaving out a `NOTES_SAY` phrase, or not carrying exactly one
    count line for v6.6.0."""
    problems = []
    heading = HEADING_660.search(changelog)
    links = CHANGELOG_LINK.findall(notes)
    if not heading:
        problems.append("the CHANGELOG has no `## [6.6.0] - <date>` heading")
    elif check_links.slug(heading.group(0)[3:]) not in links:
        problems.append(f"the notes do not link #{check_links.slug(heading.group(0)[3:])}")
    if "unreleased" in links:
        problems.append("the notes still link #unreleased")
    flat = _flat(notes)
    problems += [f"the notes do not say {phrase!r}" for phrase in NOTES_SAY
                 if _flat(phrase) not in flat]
    counted = NOTES_COUNT.findall(notes)
    if len(counted) != 1:
        problems.append(f"the notes carry {len(counted)} v6.6.0 count lines, not one")
    return problems


def upgrade_section(page: str) -> str | None:
    """The `### From 6.5.1 to 6.6.0` section of the existing-users page, or None."""
    start = page.find("### From 6.5.1 to 6.6.0")
    if start == -1:
        return None
    end = page.find("\n### ", start + 1)
    return page[start:end if end != -1 else len(page)]


def upgrade_problems(page: str) -> list[str]:
    """Why the existing-users page does not tell a 6.5.1 project what 6.6.0 changes: no
    `### From 6.5.1 to 6.6.0` section directly above the 6.5.0 one, or one leaving out an
    `UPGRADE_SAYS` phrase."""
    froms = re.findall(r"(?m)^### (From \S+ to \S+)\s*$", page)
    if "From 6.5.1 to 6.6.0" not in froms:
        return ["the upgrade page has no `From 6.5.1 to 6.6.0` section"]
    at = froms.index("From 6.5.1 to 6.6.0")
    problems = []
    if froms[at + 1:at + 2] != ["From 6.5.0 to 6.5.1"]:
        problems.append("the 6.6.0 section is not directly above the 6.5.1 one")
    section = _flat(upgrade_section(page) or "")
    problems += [f"the 6.6.0 section does not say {phrase!r}" for phrase in UPGRADE_SAYS
                 if phrase not in section]
    return problems


def disclosure_problems(notes: str, page: str, filed: tuple[str, ...] = FILED_IN_RUN) -> list[str]:
    """Why the known-issues page is not cut for 6.6.0: its count line missing or doubled,
    disagreeing with the notes' v6.6.0 count line, listing a Medium, or leaving out a finding
    `filed` names."""
    counted, listed = NOTES_COUNT.findall(notes), PAGE_COUNT.findall(page)
    if len(listed) != 1:
        return [f"{PAGE} carries {len(listed)} count lines, not one"]
    problems = []
    if len(counted) == 1 and counted[0] != listed[0]:
        problems.append(f"the notes disclose {'/'.join(counted[0])} (total/Medium/Low); {PAGE} "
                        f"lists {'/'.join(listed[0])}")
    if int(listed[0][1]) != 0:
        problems.append(f"{PAGE} lists {listed[0][1]} Medium findings, not none")
    problems += [f"{PAGE} does not list {bug}" for bug in filed if f"`{bug}`" not in page]
    return problems


def cut_page() -> tuple[str | None, str]:
    """`(page, how)`: the known-issues page as the v6.6.0 tag holds it once it exists, else the
    working tree's while package.json is 6.6.0. None when neither can be read as the cut."""
    if _git("rev-parse", "-q", "--verify", f"refs/tags/{TAG}^{{commit}}").returncode == 0:
        shown = _git("show", f"{TAG}:{PAGE}")
        if shown.returncode != 0:
            raise AssertionError(f"{PAGE} is not in the {TAG} tag: {shown.stderr.strip()}")
        return shown.stdout, f"the {TAG} tag"
    if _core(release()) > FLOOR:
        return None, f"the {TAG} tag is not in this copy and package.json is {release()}"
    return _read(PAGE), "the working tree"


def adr_problems(trd: str, decisions: str) -> list[str]:
    """Why the TRD does not record 6.6.0's two ADRs: the ADRs not numbered in turn, ADR-018 or
    ADR-019 missing, its Status not Accepted citing its decision, a cited decision not accepted
    in the log, a part of `ADR_PARTS` missing, or its Decision leaving out a phrase."""
    numbers = ADR_HEADING.findall(trd)
    problems = []
    if [int(n) for n in numbers] != list(range(1, len(numbers) + 1)):
        problems.append(f"the ADRs are numbered {numbers}, not in turn")
    for number, (ids, says) in ADRS.items():
        start = re.search(rf"^### ADR-{number}:", trd, re.M)
        if not start:
            problems.append(f"the TRD has no ADR-{number}")
            continue
        end = re.search(r"^#{2,3} ", trd[start.end():], re.M)
        adr = trd[start.start():start.end() + (end.start() if end else len(trd))]
        flat = _flat(adr)
        if f"**Status:** Accepted ({ids[0]}" not in flat:
            problems.append(f"ADR-{number}'s Status is not Accepted ({ids[0]}")
        problems += [f"ADR-{number} cites {did}, which the log does not hold accepted"
                     for did in ids if not accepted(decisions, did)]
        problems += [f"ADR-{number} has no {part}" for part in ADR_PARTS if part not in adr]
        decision = _flat(adr.split("**Decision:**", 1)[-1].split("**Consequences:**", 1)[0])
        problems += [f"ADR-{number}'s Decision does not say {phrase!r}" for phrase in says
                     if _flat(phrase) not in decision]
    return problems


def budget_reads(setting: str) -> int:
    """The orchestrator budget `sprint drive step` reads under `sprint.orchestrator_context_budget:
    <setting>`, in a project whose config holds only that line."""
    with tempfile.TemporaryDirectory(prefix="us1375_budget_") as d:
        root = Path(d)
        (root / "sdlc-studio").mkdir()
        (root / "sdlc-studio" / ".config.yaml").write_text(
            f"sprint:\n  orchestrator_context_budget: {setting}\n", encoding="utf-8")
        return cost_anatomy.orchestrator_budget(root)


def cache_reads(config_text: str, role: str) -> float:
    """The cache lifetime `lanes.cache_minutes` reads for `role` under `config_text`."""
    with tempfile.TemporaryDirectory(prefix="us1375_cache_") as d:
        root = Path(d)
        (root / "sdlc-studio").mkdir()
        (root / "sdlc-studio" / ".config.yaml").write_text(config_text, encoding="utf-8")
        return lanes.cache_minutes(root, role)


def cache_defaults() -> dict[str, int]:
    """Each role's shipped `routing.cache_minutes`, as `lanes.cache_minutes` returns it for a
    project whose config holds no routing."""
    return {role: int(cache_reads("{}\n", role)) for role in lanes.CACHE_ROLES}


def _sentences(text: str) -> list[str]:
    return re.split(r"(?<=[.;:])\s+", _flat(text))


def cache_claim_problems(text: str, defaults: dict[str, int]) -> list[str]:
    """Why `text` (the notes, the upgrade page's 6.6.0 section or the CHANGELOG's 6.6.0 section) misstates a role's cache default.
    It must carry the notes' or the changelog's cache sentence built from `defaults`, and no
    sentence naming `routing.cache_minutes` may say it ships at one value for every role."""
    words = {5: "five minutes", 60: "an hour"}
    builder, repair, reviewer = (defaults[r] for r in ("builder", "repair", "reviewer"))
    notes = (f"`routing.cache_minutes` ships at {builder} for the builder, {repair} for the "
             f"repair and {reviewer} for the reviewer")
    by_default = (f"{words.get(builder, builder)} by default for a builder and a reviewer, "
                  f"{words.get(repair, repair)} for a repair")
    changelog = (f"by default {words.get(builder, builder)} for a builder, "
                 f"{words.get(repair, repair)} for a repair (which resumes the builder) and "
                 f"{words.get(reviewer, reviewer)} for a reviewer")
    flat = _flat(text)
    problems = []
    if _flat(notes) not in flat and _flat(changelog) not in flat:
        problems.append("no sentence states each role's shipped cache default")
    if "(US1373)" in flat and _flat(by_default) not in flat:
        problems.append("the notes' warm-cache bullet does not state each role's default")
    for sentence in _sentences(text):
        if "cache_minutes" in sentence and "for every role" in sentence:
            problems.append(f"a sentence gives one default for every role: {sentence!r}")
    if re.search(r"five minutes by default\.", flat):
        problems.append("a sentence says five minutes by default with no role named")
    return problems


def advice_problems(text: str, advice: str) -> list[str]:
    """Why `text` does not give the five-minute-builder-card advice: it must carry `advice`, and
    no sentence may advise a builder lifetime, which no lane reads."""
    problems = [] if advice in _flat(text) else [f"it does not say to set {advice}"]
    if re.search(r"\{builder: \d+", _flat(text)):
        problems.append("it advises a builder lifetime, which no lane reads")
    return problems


def changelog_660(changelog: str) -> str:
    """The CHANGELOG's `## [6.6.0]` section, up to the `## [6.5.1]` heading."""
    start = HEADING_660.search(changelog).start()
    return changelog[start:HEADING_651.search(changelog).start()]


class ReleaseCutTests(unittest.TestCase):

    def test_every_version_home_and_the_section_name_660(self) -> None:
        """AC1. Mutants: package.json at 6.5.1; the lock's root package at 6.5.1; the stamp at
        6.5.1; no 6.6.0 heading; no 6.5.1 bound; an entry left in `[Unreleased]`; a folded
        fragment's phrase gone, or the fragment still pending; the release record gone or
        doubled. Near miss that must pass: a phrase below the 6.5.1 heading only counts there."""
        package = json.loads(_read("package.json"))
        lock = json.loads(_read("package-lock.json"))
        stamp = _read(STAMP)
        changelog = CHANGELOG.read_text(encoding="utf-8")
        releases = _read(RELEASES)
        pending = v651.pending_fragments()
        self.assertEqual([], version_problems(package, lock, stamp))
        self.assertEqual([], section_problems(changelog, releases, pending))

        version = package["version"]
        self.assertEqual(["package.json names 6.5.1, below 6.6.0",
                          f"package-lock.json's top version is {version}, not package.json's "
                          "6.5.1",
                          f"package-lock.json's root package is {version}, not package.json's "
                          "6.5.1"],
                         version_problems(dict(package, version="6.5.1"), lock, stamp))
        split = json.loads(json.dumps(lock))
        split["packages"][""]["version"] = "6.5.1"
        self.assertEqual([f"package-lock.json's root package is 6.5.1, not package.json's "
                          f"{version}"], version_problems(package, split, stamp))
        unstamped = SKILL_VERSION.sub('skill_version: "6.5.1"', stamp)
        self.assertNotEqual(stamp, unstamped)
        self.assertEqual([f"{STAMP} names skill_version 6.5.1, below 6.6.0"],
                         version_problems(package, lock, unstamped))

        heading = HEADING_660.search(changelog).group(0)
        self.assertEqual(["the CHANGELOG has no `## [6.6.0] - <date>` heading"],
                         section_problems(changelog.replace(heading, "## [6.6.0-draft]"),
                                          releases, pending))
        bound = HEADING_651.search(changelog).group(0)
        self.assertEqual(["the CHANGELOG has no `## [6.5.1]` heading below the 6.6.0 one"],
                         section_problems(changelog.replace(bound, "## [6.5.1-draft] - "),
                                          releases, pending))
        top = UNRELEASED.search(changelog).group(0)
        self.assertEqual(["`[Unreleased]` holds an entry"],
                         section_problems(changelog.replace(top, f"{top}\n\n- an entry", 1),
                                          releases, pending))
        start, end = HEADING_660.search(changelog).end(), HEADING_651.search(changelog).start()
        for unit, phrase in FOLDED.items():
            with self.subTest(unit=unit):
                body = _flat(changelog[start:end])
                self.assertIn(_flat(phrase), body)
                gone = changelog[:start] + "\n\n" + body.replace(_flat(phrase), "") + \
                    "\n\n" + changelog[end:]
                self.assertEqual([f"the 6.6.0 section does not carry {unit}'s fragment"],
                                 section_problems(gone, releases, pending))
                self.assertEqual([f"changelog.d/{unit}.md is still pending"],
                                 section_problems(changelog, releases, pending | {unit}))
        line_end = changelog.index("\n", HEADING_651.search(changelog).end())
        below = changelog[:start] + changelog[start:end].replace(
            FOLDED["US1369"], "") + changelog[end:line_end] + f"\n\n{FOLDED['US1369']}\n" + \
            changelog[line_end:]
        self.assertEqual(["the 6.6.0 section does not carry US1369's fragment"],
                         section_problems(below, releases, pending))
        lines = releases.splitlines()
        unrecorded = "\n".join(ln for ln in lines if '"version": "6.6.0"' not in ln)
        self.assertNotEqual(releases.strip(), unrecorded.strip())
        self.assertEqual([f"{RELEASES} holds 0 6.6.0 records, not one"],
                         section_problems(changelog, unrecorded, pending))
        twice = releases + next(ln for ln in lines if '"version": "6.6.0"' in ln) + "\n"
        self.assertEqual([f"{RELEASES} holds 2 6.6.0 records, not one"],
                         section_problems(changelog, twice, pending))

    def test_the_notes_and_pins_name_660(self) -> None:
        """AC2. Mutants: an install pin at v6.5.1; README's current-release line at the 6.5.1
        notes, or its list calling 6.5.1 current as well; the notes linking `#unreleased`, or
        leaving out each phrase they owe; the count line doubled; the upgrade page with no 6.6.0
        section, one below the 6.5.1 one, or one leaving out each phrase it owes; the known-issues
        page's count disagreeing with the notes', doubled, listing a Medium or leaving out a
        finding filed in the run. The upgrade advice is held to the shipped defaults."""
        version = release()
        self.assertGreaterEqual(_core(version), FLOOR)
        pages = {rel: _read(rel) for rel in PIN_PAGES}
        self.assertEqual([], v65.pin_problems(pages, version))
        notes, changelog, upgrade = _read(NOTES), CHANGELOG.read_text(encoding="utf-8"), \
            _read(UPGRADE)
        self.assertEqual([], notes_problems(notes, changelog))
        self.assertEqual([], upgrade_problems(upgrade))
        page, how = cut_page()

        ent = "docs/enterprise.md"
        pinned = dict(pages, **{ent: pages[ent].replace(f"--version v{version}",
                                                        "--version v6.5.1", 1)})
        self.assertIn(f"{ent} pins --version v6.5.1, not v{version}",
                      v65.pin_problems(pinned, version))
        lead = f"[the {version} release notes](docs/release-notes-v{version}.md)"
        self.assertIn(lead, pages["README.md"])
        stale = dict(pages, **{"README.md": pages["README.md"].replace(
            lead, "[the 6.5.1 release notes](docs/release-notes-v6.5.1.md)", 1)})
        self.assertEqual([f"README's current-release line does not link the {version} notes"],
                         v65.pin_problems(stale, version))
        item = (f"- [docs/release-notes-v{version}.md](docs/release-notes-v{version}.md)"
                " - the current release")
        both = dict(pages, **{"README.md": pages["README.md"].replace(item, (
            "- [docs/release-notes-v6.5.1.md](docs/release-notes-v6.5.1.md) - the current "
            f"release\n{item}"), 1)})
        self.assertEqual([f"README's release-notes list calls ['6.5.1', '{version}'] current, "
                          f"not only {version}"], v65.pin_problems(both, version))

        anchor = check_links.slug(HEADING_660.search(changelog).group(0)[3:])
        unlinked = notes.replace(f"#{anchor})", "#unreleased)")
        self.assertNotEqual(notes, unlinked)
        self.assertEqual([f"the notes do not link #{anchor}", "the notes still link #unreleased"],
                         notes_problems(unlinked, changelog))
        count = NOTES_COUNT.search(notes).group(0)
        for phrase in NOTES_SAY:
            with self.subTest(notes=phrase):
                flat = _flat(notes)
                self.assertIn(_flat(phrase), flat)
                self.assertEqual([f"the notes do not say {phrase!r}"],
                                 notes_problems(f"{flat.replace(_flat(phrase), '')}\n{count}",
                                                changelog))
        self.assertEqual(["the notes carry 2 v6.6.0 count lines, not one"],
                         notes_problems(notes.replace(count, f"{count}\n\n{count}", 1),
                                        changelog))

        self.assertEqual(["the upgrade page has no `From 6.5.1 to 6.6.0` section"],
                         upgrade_problems(upgrade.replace("### From 6.5.1 to 6.6.0",
                                                          "### Upgrading to 6.6.0", 1)))
        start = upgrade.index("### From 6.5.1 to 6.6.0")
        end = upgrade.index("### From 6.5.0 to 6.5.1")
        after = upgrade.index("### From 6.4 to 6.5")
        moved = upgrade[:start] + upgrade[end:after] + upgrade[start:end] + upgrade[after:]
        self.assertEqual(["the 6.6.0 section is not directly above the 6.5.1 one"],
                         upgrade_problems(moved))
        head = "### From 6.5.1 to 6.6.0\n"
        for phrase in UPGRADE_SAYS:
            with self.subTest(upgrade=phrase):
                section = _flat(upgrade[start + len(head):end])
                self.assertIn(phrase, section)
                cut = upgrade[:start] + head + "\n" + section.replace(phrase, "") + "\n\n" + \
                    upgrade[end:]
                self.assertEqual([f"the 6.6.0 section does not say {phrase!r}"],
                                 upgrade_problems(cut))

        # The upgrade advice holds against the shipped defaults and the code that reads them
        # (the 6.5.1 cut's BLOCKING finding): roles ship empty, cache_minutes ships at 5 for
        # the builder and reviewer, 60 for the repair, and 60 is read when set, and `off` or 0 reads the 150000 default.
        with tempfile.TemporaryDirectory(prefix="us1375_roles_") as d:
            (Path(d) / "sdlc-studio").mkdir()
            (Path(d) / "sdlc-studio" / ".config.yaml").write_text("{}\n", encoding="utf-8")
            roles = config.get(Path(d), "routing.roles") or {}
        self.assertEqual("", roles.get("builder"), roles)
        self.assertEqual("", roles.get("repair"))
        self.assertEqual("", roles.get("reviewer"))
        self.assertEqual(5, cache_reads("{}\n", "builder"))
        self.assertEqual(60, cache_reads("{}\n", "repair"))
        self.assertEqual(5, cache_reads("{}\n", "reviewer"))
        self.assertEqual(60, cache_reads("routing:\n  cache_minutes: {builder: 60, repair: "
                                         "60}\n", "repair"))
        self.assertEqual(5, cache_reads("routing:\n  cache_minutes: {builder: 60, repair: "
                                        "60}\n", "reviewer"))
        self.assertEqual(150000, cost_anatomy.ORCHESTRATOR_CONTEXT_BUDGET)
        self.assertEqual(150000, budget_reads("off"))
        self.assertEqual(150000, budget_reads("0"))
        self.assertEqual(300000, budget_reads("300000"))
        for rel, text in ((NOTES, notes), (UPGRADE, upgrade[start:end])):
            with self.subTest(advice=rel):
                self.assertNotIn("turns the handover off", _flat(text))

        if page is None:
            self.skipTest(how)
        self.assertEqual([], disclosure_problems(notes, page), how)
        total, mediums, lows = (int(n) for n in PAGE_COUNT.search(page).groups())
        listed = PAGE_COUNT.search(page).group(0)
        other = f"{total + 1} findings: {mediums} Medium, {lows + 1} Low."
        self.assertEqual([f"the notes disclose {total}/{mediums}/{lows} (total/Medium/Low); "
                          f"{PAGE} lists {total + 1}/{mediums}/{lows + 1}"],
                         disclosure_problems(notes, page.replace(listed, other, 1)))
        self.assertEqual([f"{PAGE} carries 2 count lines, not one"],
                         disclosure_problems(notes, page.replace(listed, f"{listed}\n\n{listed}")))
        medium = f"{total} findings: 1 Medium, {lows} Low."
        self.assertIn(f"{PAGE} lists 1 Medium findings, not none",
                      disclosure_problems(notes.replace(count, count.replace(
                          "0 Medium", "1 Medium")), page.replace(listed, medium, 1)))
        for bug in FILED_IN_RUN:
            with self.subTest(filed=bug):
                self.assertIn(f"`{bug}`", page)
                self.assertEqual([f"{PAGE} does not list {bug}"],
                                 disclosure_problems(notes, page.replace(f"`{bug}`", "`BGXXXX`")))

    def test_the_trd_records_the_66_decisions(self) -> None:
        """AC3. Mutants: ADR-018 numbered out of turn or gone; its Status citing another
        decision; a cited decision not accepted in the log; each part dropped; each phrase its
        Decision owes dropped; ADR-019 citing another decision. Near miss that must pass: a later
        ADR appended after ADR-019."""
        trd, decisions = _read(TRD), _read(DECISIONS)
        self.assertEqual([], adr_problems(trd, decisions))
        numbers = ADR_HEADING.findall(trd)
        self.assertEqual(numbers.index("017") + 1, numbers.index("018"))
        self.assertEqual(numbers.index("018") + 1, numbers.index("019"))

        following = f"{int(numbers[-1]) + 1:03d}"
        later = trd.replace("## 12. Open Technical Questions",
                            f"### ADR-{following}: A later decision\n\n"
                            "## 12. Open Technical Questions", 1)
        self.assertEqual([], adr_problems(later, decisions))
        skipped = trd.replace("### ADR-018:", "### ADR-020:", 1)
        self.assertIn(f"the ADRs are numbered {ADR_HEADING.findall(skipped)}, not in turn",
                      adr_problems(skipped, decisions))
        self.assertIn("the TRD has no ADR-018", adr_problems(skipped, decisions))
        other = trd.replace("Accepted (D0676,", "Accepted (D0675,", 1)
        self.assertEqual(["ADR-018's Status is not Accepted (D0676"],
                         adr_problems(other, decisions))
        withdrawn = decisions.replace("| D0677 |", "| D0677x |", 1)
        self.assertEqual(["ADR-019 cites D0677, which the log does not hold accepted"],
                         adr_problems(trd, withdrawn))
        again = trd.replace("Accepted (D0677,", "Accepted (D0676,", 1)
        self.assertEqual(["ADR-019's Status is not Accepted (D0677"],
                         adr_problems(again, decisions))
        for number in ADRS:
            at = trd.index(f"### ADR-{number}:")
            for part in ADR_PARTS:
                with self.subTest(adr=number, part=part):
                    dropped = trd[:at] + trd[at:].replace(part, "**Note:**", 1)
                    self.assertIn(f"ADR-{number} has no {part}", adr_problems(dropped, decisions))
        for number, (_, says) in ADRS.items():
            start = trd.index(f"### ADR-{number}:")
            line = trd.index("\n", start)
            end = line + re.search(r"^#{2,3} ", trd[line:], re.M).start()
            adr = _flat(trd[start:end])
            for phrase in says:
                with self.subTest(adr=number, phrase=phrase):
                    self.assertIn(_flat(phrase), adr)
                    cut = trd[:start] + adr.replace(_flat(phrase), "") + "\n\n" + trd[end:]
                    self.assertEqual([f"ADR-{number}'s Decision does not say {phrase!r}"],
                                     adr_problems(cut, decisions))

    def test_the_notes_say_only_what_the_lane_brief_prints_for_an_unmapped_model(self) -> None:
        """BG1809 AC1. Runs `sprint lane brief` through its entry point on a project that maps no
        model (no routing, then `routing: on`, which maps none) and on one that maps the builder,
        reads the `Model tier:` line each prints, and holds the notes' sentence to the first.
        Mutants: the sentence promising the brief names a harness; the sentence dropping the
        inherit claim; the brief naming a model the project did not declare."""
        sentence = _flat(_read(NOTES))
        start = sentence.index("Where `routing.models` maps no tier")
        sentence = sentence[start:sentence.index(". ", start) + 1]
        self.assertNotIn("the brief says so", sentence)
        self.assertIn("the builder and reviewer inherit the session's model", sentence)
        self.assertIn("names no model", sentence)
        base = _load("_cut_v66_effort", SCRIPTS / "tests" / "test_effort_setting.py")
        if not base.HAVE_YAML:
            self.skipTest("the project config is read through PyYAML")
        for cfg in ("", "routing: on\n"):
            with self.subTest(config=cfg), tempfile.TemporaryDirectory() as d:
                [line] = [ln for ln in base._brief(base._project(d, cfg)).splitlines()
                          if ln.startswith("Model tier:")]
                self.assertIn("the builder and reviewer inherit the session's model", line)
                self.assertNotIn("(model ", line)
                self.assertNotIn("harness", line)
        mapped = "routing:\n  models: {medium: acme-1}\n  roles: {builder: medium}\n"
        with tempfile.TemporaryDirectory() as d:
            [line] = [ln for ln in base._brief(base._project(d, mapped)).splitlines()
                      if ln.startswith("Model tier:")]
            self.assertIn("(model acme-1)", line)
            self.assertNotIn("the builder and reviewer inherit", line)

    def test_the_notes_and_changelog_state_each_roles_shipped_cache_default(self) -> None:
        """BG1812 AC1 and AC2. Reads each role's default through `lanes.cache_minutes` on a project
        with no routing config, holds the notes and the CHANGELOG's 6.6.0 section to it, and
        asks the upgrade advice only for the builder setting. Mutants: the notes or the
        changelog stating 5 for every role, the repair at 5, the reviewer at 60, or the advice
        asking for repair 60 again."""
        defaults = cache_defaults()
        self.assertEqual({"builder": 5, "repair": 60, "reviewer": 5}, defaults)
        notes, changelog = _read(NOTES), changelog_660(_read("CHANGELOG.md"))
        self.assertEqual([], cache_claim_problems(notes, defaults))
        self.assertEqual([], cache_claim_problems(changelog, defaults))
        upgrade = upgrade_section(_read(UPGRADE))
        self.assertEqual([], cache_claim_problems(upgrade, defaults))
        self.assertNotIn("repair: 60}", _flat(upgrade))
        self.assertNotEqual([], cache_claim_problems(upgrade.replace(
            "ships at 5 for\n   the builder, 60 for the repair and 5 for the reviewer",
            "ships at 5 for every role"), defaults))
        self.assertNotEqual([], cache_claim_problems(upgrade, {**defaults, "repair": 5}))
        flat = _flat(notes)
        self.assertNotIn("{builder: 60, repair: 60}", flat)
        for other in ({"builder": 5, "repair": 5, "reviewer": 5},
                      {"builder": 5, "repair": 60, "reviewer": 60},
                      {"builder": 60, "repair": 60, "reviewer": 5}):
            for name, text in (("notes", notes), ("changelog", changelog)):
                with self.subTest(surface=name, defaults=other):
                    self.assertNotEqual([], cache_claim_problems(text, other))
        stale = notes.replace("ships at 5 for the\nbuilder, 60 for the repair and 5 for the "
                              "reviewer", "ships at 5 for every\nrole")
        self.assertNotEqual(notes, stale)
        self.assertNotEqual([], cache_claim_problems(stale, defaults))
        self.assertNotEqual([], cache_claim_problems(
            changelog.replace("by default five minutes for a builder, an hour for a repair",
                              "five minutes by default"), defaults))
        self.assertNotEqual([], cache_claim_problems(
            notes.replace("five minutes by default for\n  a builder and a reviewer, an hour "
                          "for a repair", "five minutes by default."), defaults))

    def test_each_page_tells_a_five_minute_builder_card_to_set_the_repair_lifetime(self) -> None:
        """BG1813 AC3 and AC2. The notes, the CHANGELOG's 6.6.0 section and the upgrade page's step
        each tell a project whose builder card keeps the five-minute cache to set
        `routing.cache_minutes: {repair: 5}`, and none promises the builder key, which no lane
        reads. The reference row says so too. Mutants: any one page dropping the advice, or
        advising `{builder: 60}` again, or the row not saying no lane reads the builder's."""
        advice = "`routing.cache_minutes: {repair: 5}`"
        pages = {"notes": _read(NOTES), "changelog": changelog_660(_read("CHANGELOG.md")),
                 "upgrade": upgrade_section(_read(UPGRADE))}
        for name, text in pages.items():
            with self.subTest(page=name):
                self.assertEqual([], advice_problems(text, advice))
                self.assertNotEqual([], advice_problems(text.replace(advice, "nothing"), advice))
                self.assertNotEqual([], advice_problems(text + " set {builder: 60}.", advice))
        # the notes say it twice: in the US1373 bullet and in the cache-lifetime paragraph
        self.assertEqual(2, _flat(pages["notes"]).count(advice))
        row = next(ln for ln in _read(
            ".claude/skills/sdlc-studio/reference-config.md").splitlines()
            if ln.startswith("| `routing.cache_minutes.builder`"))
        flat = _flat(row)
        self.assertIn("No lane reads the `builder` lifetime today", flat)
        self.assertIn("`repair` is the lifetime `sprint lane brief --repair` reads", flat)
        self.assertIn("`reviewer` the one `sprint drive step` reads", flat)

    def test_the_notes_pin_the_unmapped_model_sentence_whole(self) -> None:
        """BG1809's gap, BG1812 AC3. The notes' sentence is held whole, so a rewrite that adds a
        promise the brief does not print fails; a role on a tier `routing.models` does not map
        prints the same inherit line, which the sentence covers. Mutant: the sentence gaining
        `and tells a harness that cannot choose a model so`."""
        whole = ("Where `routing.models` maps no tier to a model, the brief's `Model tier:` line "
                 "says the builder and reviewer inherit the session's model and names no model, "
                 "so a harness that cannot choose a model per agent runs as before.")
        flat = _flat(_read(NOTES))
        self.assertEqual(1, flat.count(whole))
        start = flat.index("Where `routing.models` maps no tier")
        self.assertEqual(whole, flat[start:flat.index(". ", start) + 1])
        self.assertNotIn(whole.replace("runs as before", "runs as before and is told so"), flat)
        base = _load("_cut_v66_effort2", SCRIPTS / "tests" / "test_effort_setting.py")
        if not base.HAVE_YAML:
            self.skipTest("the project config is read through PyYAML")
        with tempfile.TemporaryDirectory() as d:
            [line] = [ln for ln in base._brief(base._project(
                d, "routing:\n  roles: {builder: medium}\n")).splitlines()
                if ln.startswith("Model tier:")]
        self.assertIn("declares no model for it", line)
        self.assertIn("the builder and reviewer inherit the session's model", line)
        self.assertNotIn("(model ", line)
        self.assertNotIn("harness", line)


if __name__ == "__main__":
    unittest.main()
