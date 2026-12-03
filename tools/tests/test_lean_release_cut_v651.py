"""US1360: v6.5.1 is cut through the shipped release path.

Every check returns its problems and is run on mutated copies, which it must refuse. Each stays
true after later releases, because `gate.py --release` runs every story's Verify at each cut:
the versions are read as at or above 6.5.1, the CHANGELOG range is bounded by the `## [6.5.0]`
heading, the install pins are held to the release package.json declares, the ADRs are held to
their place in the sequence rather than to being the last, and the known-issues page is judged
at the v6.5.1 tag once it exists, else in the working tree while package.json is 6.5.1. A copy
without the tag whose package.json has moved past 6.5.1 skips that one check, naming why.

Run from the repo root:
    python3 -m pytest tools/tests/test_lean_release_cut_v651.py
"""
from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPTS = REPO / ".claude" / "skills" / "sdlc-studio" / "scripts"
CHANGELOG = REPO / "CHANGELOG.md"
NOTES = "docs/release-notes-v6.5.1.md"
PAGE = "docs/known-issues.md"
UPGRADE = "docs/existing-users.md"
RELEASES = "sdlc-studio/reports/releases.jsonl"
STAMP = "sdlc-studio/.version"
TRD = "sdlc-studio/trd.md"
DECISIONS = "sdlc-studio/decisions.md"
TAG = "v6.5.1"
FLOOR = (6, 5, 1)
PIN_PAGES = ("README.md", "docs/INSTALL.md", "docs/enterprise.md")


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


check_links = _load("_cut_v651_check_links", REPO / "tools" / "check_links.py")
sys.path.insert(0, str(SCRIPTS))
import critic  # noqa: E402
#: The shipped git-fixture helper, so every git child runs with the skill tests' confinement.
gitutil = _load("_cut_v651_gitutil", SCRIPTS / "tests" / "gitutil.py")
#: The 6.5.0 cut's pin check, which already reads the release from package.json.
v65 = _load("_cut_v651_v65", REPO / "tools" / "tests" / "test_lean_release_cut_v65.py")

#: Each unit of RUN-01M8P5VR whose fragment the cut folds, with a phrase its fragment carries.
#: The fold does not add a unit's id, so the section is known to hold each by its own words.
FOLDED = {
    "US1354": "`critic.py record` keeps it as the unit's own finding",
    "US1355": "`sprint lane accept` holds an APPROVE whose findings include a `[gap]`",
    "US1356": "Each shipped review seat card, the QA, product and engineering amigos",
    "US1357": "is now that REJECT's re-review (US1357)",
    "US1358": "briefs a high-risk unit's repair to the seat whose REJECT stands",
    "US1359": "The sprint report gains a Review yield appendix",
    "US1360": "The v6.5.1 release notes, `docs/release-notes-v6.5.1.md`",
    "US1361": "now keeps a one-hour prompt cache",
    "US1362": "An irreversible action waits for the operator on its own",
    "US1363": "The `[gap]` hold is now an opt-in setting, `review.gap_hold`",
    "US1364": "This repository now reviews its own work at the level the skill ships",
    "US1365": "A review brief no longer replays the author's recorded mutants by default",
    "BG1786": "no longer counts one transcript twice in the run (BG1786)",
    "BG1795": "The run meter now reads the transcript of each agent Claude Code's Workflow tool",
    "BG1796": "The shipped price table now lists Claude Fable 5.2 and Claude Mythos 5.2",
    "BG1797": "An approach-first builder's note now outlives the hand-back of its worktree",
    "BG1798": "The 6.5.0 release-notes test no longer reads a tag-less copy's working tree",
    "BG1800": "A project's second release record no longer names every report signed before",
}
#: What the notes must say (AC2): why the default review returns to v6.4's level, each check
#: now opt-in with its setting, and the builder's cache, the meter, the price table and the
#: irreversible action, each by the unit that delivered it.
NOTES_SAY = ("## What changed for your review cost", "for no measured gain", "v6.4's level",
             "D0670", "CR0759", "`review.solution_review`", "`review.gap_hold`", "US1363",
             "`review.mutant_replay`", "US1365", "one-hour prompt cache", "US1361", "BG1795",
             "BG1796", "An irreversible action waits on its own", "US1362",
             "The gap hold is new in 6.5.1", "`panel` alone")
#: What the upgrade page's 6.5.1 section must tell an upgrading project.
UPGRADE_SAYS = ("for no measured gain", "v6.4's level", "D0670", "`review.solution_review`",
                "`review.gap_hold: on`", "`review.mutant_replay: on`", "cacheTtl: 1h",
                "The gap hold, new in 6.5.1", "`panel` alone")
#: Each ADR this cut adds: its number, the decision its Status cites, and what its Decision says.
ADRS = {
    "016": ("D0659 as amended by D0670", ("D0659", "D0670"),
            ("`[gap]`", "never blocks", "Only `[regression]` and a `[new]` behaviour defect "
             "block", "lists each gap as owed", "`review.gap_hold: on`",
             "`review.solution_review`", "`review.mutant_replay`", "at the light tier",
             "only the seat whose REJECT stands is briefed")),
    "017": ("D0663", ("D0663",),
            ("`sdlc-builder`", "`experimental: {cacheTtl: 1h}`", "`sdlc-reviewer` keeps the "
             "five-minute default")),
}
ADR_PARTS = ("**Context:**", "**Alternatives considered:**", "**Decision:**", "**Consequences:**")

CHANGELOG_LINK = re.compile(r"\]\(\.\./CHANGELOG\.md#([\w-]+)\)")
HEADING_651 = re.compile(r"^## \[6\.5\.1\] - \d{4}-\d{2}-\d{2}$", re.M)
HEADING_650 = re.compile(r"^## \[6\.5\.0\] - ", re.M)
UNRELEASED = re.compile(r"^## \[Unreleased\][ \t]*$", re.M)
SKILL_VERSION = re.compile(r'^skill_version:\s*"?([^"\s#]+)"?', re.M)
NOTES_COUNT = re.compile(r"^\*\*v6\.5\.1 discloses (\d+) open defects: (\d+) Medium, (\d+) "
                         r"Low\.\*\*$", re.M)
PAGE_COUNT = re.compile(r"^(\d+) findings: (\d+) Medium, (\d+) Low\.$", re.M)
ADR_HEADING = re.compile(r"^### ADR-(\d+):", re.M)


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True,
                          env=gitutil.git_env(), timeout=120, check=False)


def _core(version: str) -> tuple[int, ...]:
    """The numeric core of `version` (`6.5.1-rc.1` gives `(6, 5, 1)`), or `()` unread."""
    m = re.match(r"(\d+)\.(\d+)\.(\d+)", str(version or ""))
    return tuple(int(p) for p in m.groups()) if m else ()


def _read(rel: str) -> str:
    return (REPO / rel).read_text(encoding="utf-8")


def _flat(text: str) -> str:
    return " ".join(text.split())


def release() -> str:
    """The release package.json declares."""
    return json.loads(_read("package.json"))["version"]


def version_problems(package: dict, lock: dict, stamp: str) -> list[str]:
    """Why package.json, package-lock.json and the project stamp do not carry the release: the
    package below 6.5.1, the lock's top or root-package version not the package's, or the
    stamp's skill_version below 6.5.1."""
    problems = []
    version = package.get("version", "")
    if _core(version) < FLOOR:
        problems.append(f"package.json names {version or 'no version'}, below 6.5.1")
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
        problems.append(f"{STAMP} names skill_version {stamped or 'none'}, below 6.5.1")
    return problems


def pending_fragments() -> set[str]:
    """The stems of the fragments `changelog.d/` still holds; empty once the cut has removed it."""
    fragments = REPO / "changelog.d"
    return {p.stem for p in fragments.glob("*.md")} if fragments.is_dir() else set()


def section_problems(changelog: str, releases: str, pending: set[str]) -> list[str]:
    """Why the CHANGELOG's 6.5.1 section is not the cut's: no `## [6.5.1] - <date>` heading, no
    `## [6.5.0]` heading below it to bound it, `[Unreleased]` holding an entry, a folded unit's
    phrase missing from the range or its fragment still pending (`pending` holds the stems of
    `changelog.d/`), or the release record the cut appends not written exactly once."""
    heading = HEADING_651.search(changelog)
    if not heading:
        return ["the CHANGELOG has no `## [6.5.1] - <date>` heading"]
    bound = HEADING_650.search(changelog, heading.end())
    if not bound:
        return ["the CHANGELOG has no `## [6.5.0]` heading below the 6.5.1 one"]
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
            problems.append(f"the 6.5.1 section does not carry {unit}'s fragment")
        if unit in pending:
            problems.append(f"changelog.d/{unit}.md is still pending")
    records = [json.loads(line) for line in releases.splitlines() if line.strip()]
    cut = [r for r in records if r.get("version") == "6.5.1"]
    if len(cut) != 1:
        problems.append(f"{RELEASES} holds {len(cut)} 6.5.1 records, not one")
    return problems


def notes_problems(notes: str, changelog: str) -> list[str]:
    """Why the 6.5.1 notes are not the cut's: not linking the CHANGELOG's `## [6.5.1]` section,
    still linking `[Unreleased]`, leaving out a `NOTES_SAY` phrase, or not carrying exactly one
    count line for v6.5.1."""
    problems = []
    heading = HEADING_651.search(changelog)
    links = CHANGELOG_LINK.findall(notes)
    if not heading:
        problems.append("the CHANGELOG has no `## [6.5.1] - <date>` heading")
    elif check_links.slug(heading.group(0)[3:]) not in links:
        problems.append(f"the notes do not link #{check_links.slug(heading.group(0)[3:])}")
    if "unreleased" in links:
        problems.append("the notes still link #unreleased")
    flat = _flat(notes)
    problems += [f"the notes do not say {phrase!r}" for phrase in NOTES_SAY
                 if _flat(phrase) not in flat]
    counted = NOTES_COUNT.findall(notes)
    if len(counted) != 1:
        problems.append(f"the notes carry {len(counted)} v6.5.1 count lines, not one")
    return problems


def upgrade_problems(page: str) -> list[str]:
    """Why the existing-users page does not tell a 6.5.0 project what 6.5.1 changes: no
    `### From 6.5.0 to 6.5.1` section directly above the 6.4 one, or one leaving out an
    `UPGRADE_SAYS` phrase."""
    froms = re.findall(r"(?m)^### (From \S+ to \S+)\s*$", page)
    if "From 6.5.0 to 6.5.1" not in froms:
        return ["the upgrade page has no `From 6.5.0 to 6.5.1` section"]
    at = froms.index("From 6.5.0 to 6.5.1")
    problems = []
    if froms[at + 1:at + 2] != ["From 6.4 to 6.5"]:
        problems.append("the 6.5.1 section is not directly above the 6.4 to 6.5 one")
    start = page.index("### From 6.5.0 to 6.5.1")
    end = page.find("\n### ", start + 1)
    section = _flat(page[start:end if end != -1 else len(page)])
    problems += [f"the 6.5.1 section does not say {phrase!r}" for phrase in UPGRADE_SAYS
                 if phrase not in section]
    return problems


def solution_review_takes(settings: str) -> bool:
    """Whether `critic.solution_review_reason`, which `sprint lane land` reads, takes a 3-point
    unit for a solution review under the `review.solution_review` block `settings`."""
    with tempfile.TemporaryDirectory(prefix="us1360_sr_") as d:
        root = Path(d)
        (root / "sdlc-studio" / "stories").mkdir(parents=True)
        (root / "sdlc-studio" / ".config.yaml").write_text(
            "review:\n  solution_review:\n" + settings, encoding="utf-8")
        (root / "sdlc-studio" / "stories" / "US0001-a-unit.md").write_text(
            "# US0001: A unit\n\n> **Status:** Ready\n> **Points:** 3\n", encoding="utf-8")
        return critic.solution_review_reason(root, "US0001") is not None


def disclosure_problems(notes: str, page: str) -> list[str]:
    """Why the known-issues page is not cut for 6.5.1: its count line missing or doubled, or
    disagreeing with the notes' v6.5.1 count line."""
    counted, listed = NOTES_COUNT.findall(notes), PAGE_COUNT.findall(page)
    if len(listed) != 1:
        return [f"{PAGE} carries {len(listed)} count lines, not one"]
    if len(counted) == 1 and counted[0] != listed[0]:
        return [f"the notes disclose {'/'.join(counted[0])} (total/Medium/Low); {PAGE} lists "
                f"{'/'.join(listed[0])}"]
    return []


def cut_page() -> tuple[str | None, str]:
    """`(page, how)`: the known-issues page as the v6.5.1 tag holds it once it exists, else the
    working tree's while package.json is 6.5.1. None when neither can be read as the cut."""
    if _git("rev-parse", "-q", "--verify", f"refs/tags/{TAG}^{{commit}}").returncode == 0:
        shown = _git("show", f"{TAG}:{PAGE}")
        if shown.returncode != 0:
            raise AssertionError(f"{PAGE} is not in the {TAG} tag: {shown.stderr.strip()}")
        return shown.stdout, f"the {TAG} tag"
    if _core(release()) > FLOOR:
        return None, f"the {TAG} tag is not in this copy and package.json is {release()}"
    return _read(PAGE), "the working tree"


def accepted(decisions: str, did: str) -> bool:
    """True when `decisions` holds `did`'s row with the status `accepted`."""
    row = next((ln for ln in decisions.splitlines() if ln.startswith(f"| {did} |")), "")
    return [c.strip() for c in row.split("|")][-4:-3] == ["accepted"]


def adr_problems(trd: str, decisions: str) -> list[str]:
    """Why the TRD does not record 6.5.1's two ADRs: the ADRs not numbered in turn, ADR-016 or
    ADR-017 missing, its Status not Accepted citing its decision, a cited decision not accepted
    in the log, a part of `ADR_PARTS` missing, or its Decision leaving out a phrase."""
    numbers = ADR_HEADING.findall(trd)
    problems = []
    if [int(n) for n in numbers] != list(range(1, len(numbers) + 1)):
        problems.append(f"the ADRs are numbered {numbers}, not in turn")
    for number, (cites, ids, says) in ADRS.items():
        start = re.search(rf"^### ADR-{number}:", trd, re.M)
        if not start:
            problems.append(f"the TRD has no ADR-{number}")
            continue
        end = re.search(r"^#{2,3} ", trd[start.end():], re.M)
        adr = trd[start.start():start.end() + (end.start() if end else len(trd))]
        flat = _flat(adr)
        if f"**Status:** Accepted ({cites}" not in flat:
            problems.append(f"ADR-{number}'s Status is not Accepted ({cites}")
        problems += [f"ADR-{number} cites {did}, which the log does not hold accepted"
                     for did in ids if not accepted(decisions, did)]
        problems += [f"ADR-{number} has no {part}" for part in ADR_PARTS if part not in adr]
        decision = _flat(adr.split("**Decision:**", 1)[-1].split("**Consequences:**", 1)[0])
        problems += [f"ADR-{number}'s Decision does not say {phrase!r}" for phrase in says
                     if _flat(phrase) not in decision]
    return problems


class ReleaseCutTests(unittest.TestCase):

    def test_every_version_home_and_the_section_name_651(self) -> None:
        """AC1. Mutants: package.json at 6.5.0; the lock's root package at 6.5.0; the stamp at
        6.5.0; no 6.5.1 heading; no 6.5.0 bound; an entry left in `[Unreleased]`; a folded
        fragment's phrase gone, or the fragment still pending; the release record gone or
        doubled. Near miss that must pass: a phrase below the 6.5.0 heading only counts there."""
        package = json.loads(_read("package.json"))
        lock = json.loads(_read("package-lock.json"))
        stamp = _read(STAMP)
        changelog = CHANGELOG.read_text(encoding="utf-8")
        releases = _read(RELEASES)
        pending = pending_fragments()
        self.assertEqual([], version_problems(package, lock, stamp))
        self.assertEqual([], section_problems(changelog, releases, pending))

        version = package["version"]
        self.assertEqual(["package.json names 6.5.0, below 6.5.1",
                          f"package-lock.json's top version is {version}, not package.json's "
                          "6.5.0",
                          f"package-lock.json's root package is {version}, not package.json's "
                          "6.5.0"],
                         version_problems(dict(package, version="6.5.0"), lock, stamp))
        split = json.loads(json.dumps(lock))
        split["packages"][""]["version"] = "6.5.0"
        self.assertEqual([f"package-lock.json's root package is 6.5.0, not package.json's "
                          f"{version}"], version_problems(package, split, stamp))
        unstamped = SKILL_VERSION.sub('skill_version: "6.5.0"', stamp)
        self.assertNotEqual(stamp, unstamped)
        self.assertEqual([f"{STAMP} names skill_version 6.5.0, below 6.5.1"],
                         version_problems(package, lock, unstamped))

        heading = HEADING_651.search(changelog).group(0)
        self.assertEqual(["the CHANGELOG has no `## [6.5.1] - <date>` heading"],
                         section_problems(changelog.replace(heading, "## [6.5.1-draft]"),
                                          releases, pending))
        bound = HEADING_650.search(changelog).group(0)
        self.assertEqual(["the CHANGELOG has no `## [6.5.0]` heading below the 6.5.1 one"],
                         section_problems(changelog.replace(bound, "## [6.5.0-draft] - "),
                                          releases, pending))
        top = UNRELEASED.search(changelog).group(0)
        self.assertEqual(["`[Unreleased]` holds an entry"],
                         section_problems(changelog.replace(top, f"{top}\n\n- an entry", 1),
                                          releases, pending))
        start, end = HEADING_651.search(changelog).end(), HEADING_650.search(changelog).start()
        for unit, phrase in FOLDED.items():
            with self.subTest(unit=unit):
                body = _flat(changelog[start:end])
                self.assertIn(_flat(phrase), body)
                gone = changelog[:start] + "\n\n" + body.replace(_flat(phrase), "") + \
                    "\n\n" + changelog[end:]
                self.assertEqual([f"the 6.5.1 section does not carry {unit}'s fragment"],
                                 section_problems(gone, releases, pending))
                self.assertEqual([f"changelog.d/{unit}.md is still pending"],
                                 section_problems(changelog, releases, pending | {unit}))
        self.assertIn(FOLDED["US1359"], changelog[start:end])
        line_end = changelog.index("\n", HEADING_650.search(changelog).end())
        below = changelog[:start] + changelog[start:end].replace(
            FOLDED["US1359"], "") + changelog[end:line_end] + f"\n\n{FOLDED['US1359']}\n" + \
            changelog[line_end:]
        self.assertEqual(["the 6.5.1 section does not carry US1359's fragment"],
                         section_problems(below, releases, pending))
        lines = releases.splitlines()
        unrecorded = "\n".join(ln for ln in lines if '"version": "6.5.1"' not in ln)
        self.assertNotEqual(releases.strip(), unrecorded.strip())
        self.assertEqual([f"{RELEASES} holds 0 6.5.1 records, not one"],
                         section_problems(changelog, unrecorded, pending))
        twice = releases + next(ln for ln in lines if '"version": "6.5.1"' in ln) + "\n"
        self.assertEqual([f"{RELEASES} holds 2 6.5.1 records, not one"],
                         section_problems(changelog, twice, pending))

    def test_the_notes_and_pins_name_651(self) -> None:
        """AC2. Mutants: an install pin at v6.5.0; README's current-release line at the 6.5.0
        notes, or its list calling 6.5.0 current as well; the notes linking `#unreleased`, or
        leaving out each phrase they owe; the count line doubled; the upgrade page with no 6.5.1
        section, one below the 6.4 one, or one leaving out each phrase it owes; the known-issues
        page's count disagreeing with the notes' or doubled."""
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
                                                        "--version v6.5.0", 1)})
        self.assertIn(f"{ent} pins --version v6.5.0, not v{version}",
                      v65.pin_problems(pinned, version))
        lead = f"[the {version} release notes](docs/release-notes-v{version}.md)"
        self.assertIn(lead, pages["README.md"])
        stale = dict(pages, **{"README.md": pages["README.md"].replace(
            lead, "[the 6.5.0 release notes](docs/release-notes-v6.5.0.md)", 1)})
        self.assertEqual([f"README's current-release line does not link the {version} notes"],
                         v65.pin_problems(stale, version))
        item = (f"- [docs/release-notes-v{version}.md](docs/release-notes-v{version}.md)"
                " - the current release")
        both = dict(pages, **{"README.md": pages["README.md"].replace(item, (
            "- [docs/release-notes-v6.5.0.md](docs/release-notes-v6.5.0.md) - the current "
            f"release\n{item}"), 1)})
        self.assertEqual([f"README's release-notes list calls ['6.5.0', '{version}'] current, "
                          f"not only {version}"], v65.pin_problems(both, version))

        anchor = check_links.slug(HEADING_651.search(changelog).group(0)[3:])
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
        self.assertEqual(["the notes carry 2 v6.5.1 count lines, not one"],
                         notes_problems(notes.replace(count, f"{count}\n\n{count}", 1),
                                        changelog))

        self.assertEqual(["the upgrade page has no `From 6.5.0 to 6.5.1` section"],
                         upgrade_problems(upgrade.replace("### From 6.5.0 to 6.5.1",
                                                          "### Upgrading to 6.5.1", 1)))
        start = upgrade.index("### From 6.5.0 to 6.5.1")
        end = upgrade.index("### From 6.4 to 6.5")
        moved = upgrade[:start] + upgrade[end:upgrade.index("### From 6.3 to 6.4")] + \
            upgrade[start:end] + upgrade[upgrade.index("### From 6.3 to 6.4"):]
        self.assertEqual(["the 6.5.1 section is not directly above the 6.4 to 6.5 one"],
                         upgrade_problems(moved))
        head = "### From 6.5.0 to 6.5.1\n"
        for phrase in UPGRADE_SAYS:
            with self.subTest(upgrade=phrase):
                section = _flat(upgrade[start + len(head):end])
                self.assertIn(phrase, section)
                cut = upgrade[:start] + head + "\n" + section.replace(phrase, "") + "\n\n" + \
                    upgrade[end:]
                self.assertEqual([f"the 6.5.1 section does not say {phrase!r}"],
                                 upgrade_problems(cut))

        # The upgrade advice holds against the code and the 6.5.0 tag (the round-1 REJECT): the
        # pages say `panel` alone turns nothing on, and the gap hold is new in 6.5.1.
        self.assertFalse(solution_review_takes("    panel: [qa]\n"))
        self.assertTrue(solution_review_takes("    min_points: 3\n    panel: [qa]\n"))
        self.assertTrue(solution_review_takes("    risk_classes: [standard]\n"))
        for rel, text in ((NOTES, notes), (UPGRADE, upgrade[start:end])):
            with self.subTest(advice=rel):
                self.assertNotIn("To keep a check 6.5.0 ran", _flat(text))
        defaults = ".claude/skills/sdlc-studio/templates/config-defaults.yaml"
        shipped = _git("show", f"v6.5.0:{defaults}")
        if shipped.returncode == 0:
            self.assertNotIn("gap_hold", shipped.stdout, "the gap hold shipped in 6.5.0")
            self.assertIn("gap_hold", _read(defaults))

        if page is None:
            self.skipTest(how)
        self.assertEqual([], disclosure_problems(notes, page), how)
        listed = PAGE_COUNT.search(page).group(0)
        total, mediums, lows = (int(n) for n in PAGE_COUNT.search(page).groups())
        other = f"{total + 1} findings: {mediums} Medium, {lows + 1} Low."
        self.assertEqual([f"the notes disclose {total}/{mediums}/{lows} (total/Medium/Low); "
                          f"{PAGE} lists {total + 1}/{mediums}/{lows + 1}"],
                         disclosure_problems(notes, page.replace(listed, other, 1)))
        self.assertEqual([f"{PAGE} carries 2 count lines, not one"],
                         disclosure_problems(notes, page.replace(listed, f"{listed}\n\n{listed}")))

    def test_the_trd_records_adr_016_and_017(self) -> None:
        """AC3. Mutants: ADR-016 numbered out of turn or gone; its Status citing D0659 alone; a
        cited decision not accepted in the log; each part dropped; each phrase its Decision
        owes dropped; ADR-017 citing another decision. Near miss that must pass: a later ADR
        appended after the last one."""
        trd, decisions = _read(TRD), _read(DECISIONS)
        self.assertEqual([], adr_problems(trd, decisions))
        numbers = ADR_HEADING.findall(trd)
        self.assertEqual(numbers.index("015") + 1, numbers.index("016"))
        self.assertEqual(numbers.index("016") + 1, numbers.index("017"))

        following = f"{int(numbers[-1]) + 1:03d}"
        later = trd.replace("## 12. Open Technical Questions",
                            f"### ADR-{following}: A later decision\n\n"
                            "## 12. Open Technical Questions", 1)
        self.assertEqual([], adr_problems(later, decisions))
        skipped = trd.replace("### ADR-016:", "### ADR-018:", 1)
        self.assertIn(f"the ADRs are numbered {ADR_HEADING.findall(skipped)}, not in turn",
                      adr_problems(skipped, decisions))
        self.assertIn("the TRD has no ADR-016", adr_problems(skipped, decisions))
        alone = trd.replace("Accepted (D0659 as amended by D0670", "Accepted (D0659", 1)
        self.assertEqual(["ADR-016's Status is not Accepted (D0659 as amended by D0670"],
                         adr_problems(alone, decisions))
        withdrawn = decisions.replace("| D0670 |", "| D0670x |", 1)
        self.assertEqual(["ADR-016 cites D0670, which the log does not hold accepted"],
                         adr_problems(trd, withdrawn))
        other = trd.replace("Accepted (D0663,", "Accepted (D0662,", 1)
        self.assertEqual(["ADR-017's Status is not Accepted (D0663"],
                         adr_problems(other, decisions))
        at = trd.index("### ADR-016:")
        for part in ADR_PARTS:
            with self.subTest(part=part):
                dropped = trd[:at] + trd[at:].replace(part, "**Note:**", 1)
                self.assertIn(f"ADR-016 has no {part}", adr_problems(dropped, decisions))
        for number, (_, _, says) in ADRS.items():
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


if __name__ == "__main__":
    unittest.main()
