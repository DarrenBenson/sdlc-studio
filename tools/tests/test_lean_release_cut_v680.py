"""US1485: v6.8.0 is cut through the shipped release path.

Each check returns its problems and is run on a mutated copy it must refuse. Each stays true
after later releases, because `gate.py --release` runs every story's Verify at each cut: the
versions are read as at or above 6.8.0, the CHANGELOG range is bounded by the `## [6.7.0]`
heading, the install pins are held to the release package.json declares, and the known-issues
page is judged at the v6.8.0 tag once it exists, else in the working tree while package.json is
6.8.0. A copy without the tag whose package.json has moved past 6.8.0 skips that one check.

The helpers come from the first 6.6 cut's module, as every cut's module since reuses them.

Run from the repo root:
    python3 -m pytest tools/tests/test_lean_release_cut_v680.py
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


#: The first 6.6 cut's helpers, which read the repository, not the release they were written for.
v66 = _load("_cut_v680_v66", REPO / "tools" / "tests" / "test_lean_release_cut_v66.py")
v651, v65 = v66.v651, v66.v65
_core, _read, _flat, _git = v66._core, v66._read, v66._flat, v66._git
release, check_links = v66.release, v66.check_links

FLOOR = (6, 8, 0)
TAG = "v6.8.0"
NOTES = "docs/release-notes-v6.8.0.md"
PAGE = "docs/known-issues.md"
UPGRADE = "docs/existing-users.md"
RELEASES = "sdlc-studio/reports/releases.jsonl"
STAMP = "sdlc-studio/.version"
SPECS = ("sdlc-studio/prd.md", "sdlc-studio/trd.md", "sdlc-studio/tsd.md")
HEADING_680 = re.compile(r"^## \[6\.8\.0\] - \d{4}-\d{2}-\d{2}$", re.M)
HEADING_670 = re.compile(r"^## \[6\.7\.0\] - ", re.M)
NOTES_COUNT = re.compile(r"^\*\*v6\.8\.0 discloses (\d+) open defects: (\d+) Medium, (\d+) "
                         r"Low\.\*\*$", re.M)
VERSION_FIELD = re.compile(r"^(?:> )?\*\*Version:\*\* (\S+)", re.M)
#: The entries of the 133 the cut folded that described how a copy of outside text was recognised.
#: BG2142's second fix, made after the cut, removed that comparison before the release, so one
#: entry says what 6.8.0 does and none of these may come back.
REPLACED = {
    "BG2138": "The review brief's unit diff for a unit of",
    "BG2139": "The review brief's unit diff fences the workspace files",
    "BG2160": 'A brief fences copied outside text written in a',
    "BG2161": "The review brief's unit diff finds a copy of",
    "BG2169": 'A brief fences a copied title that ends in',
    "BG2170": "The review brief's unit diff finds a sentence split",
    "BG2173": 'A copied title whose single letter is in quotes,',
    "BG2174": "The review brief's unit diff fences a copied title",
    "BG2176": 'A brief fences a copy of outside text that',
    "BG2178": 'A brief reads markdown and HTML by their own',
    "BG2179": 'The page on outside text names one more shape',
    "BG2180": 'A brief in a project that holds outside text',
    "BG2185": 'A copy of outside text retyped with curly quotes',
}
#: A phrase from each other fragment the cut folds, each found once in the 6.8.0 section and
#: nowhere else in the CHANGELOG. BG2142's is the entry that stands for `REPLACED`.
FOLDED = {
    "BG2082": "**BG2082: the close's carve-out reads code the way CommonMark",
    "BG2083": 'A delivery REJECT recorded at the review cap now',
    "BG2084": "**BG2084: lane run and lane return read a unit's",
    "BG2085": '**BG2085: `sprint lane run` runs a repair.** A unit',
    "BG2086": 'The paperwork a review-cap carry writes is now taken',
    "BG2087": '**BG2087: a retired config default or an added test',
    "BG2088": 'help/status.md no longer shows an INTEGRITY section `status.py dashboard`',
    "BG2089": "The release cut's evidence pack check no longer calls",
    "BG2094": "The dollars baseline behind the plan's cost budget and",
    "BG2095": '**BG2095: `Answered-by:` releases a lane question only with an',
    "BG2096": '`sprint.py lane return` and `lane accept` now take their',
    "BG2097": '**BG2097: the reconcile reference no longer describes a status',
    "BG2098": '**BG2098: re-closing an older report keeps its row in',
    "BG2099": '**BG2099: an added or removed skill test module meets',
    "BG2100": "`markdown-it-py` (import name `markdown_it`), which `gate.py` reads a document's",
    "BG2101": "**BG2101: a lane question's `Answered-by:` release check closes the",
    "BG2102": "The drive's round-2 handover brief is now taken at",
    "BG2103": "The evidence annex's Report envelope keys table now lists",
    "BG2104": '`HostScopeTests._path_without` in `tools/tests/test_gate_prereqs.py` skips a PATH entry it cannot',
    "BG2105": '**BG2105: a lane brief carries only the build lessons',
    "BG2106": '**BG2106: the evidence annex reads 1.12 for the `dollar_basis`',
    "BG2107": "**BG2107: the PRD's Changelog table names the evidence annex's",
    "BG2108": '**A commit that changes `sdlc-studio/prd.md` is refused by the',
    "BG2109": '**BG2109: the release verify ceiling test gives the same',
    "BG2110": '**BG2110: an unrecognised `gate.full_verify_every` no longer disables the scheduled',
    "BG2111": '**BG2111: a criterion red on any Verify line is',
    "BG2112": '**BG2112: the shipped builder and reviewer agent cards carry',
    "BG2113": '**BG2113: `test_sprint.py` ends with its `__main__` guard.** The guard',
    "BG2114": '**BG2114: `reference-config.md` documents `gate.flake_bug_after` and `gate.solo_retry_timeout_factor`.** Each has a',
    "BG2115": "**BG2115: the commit hooks' test selection reaches the repo-wide",
    "BG2116": '**BG2116: two passing tests no longer print an uncaptured',
    "BG2117": '**BG2117: US1444 AC2 verifies on the Lint run.** Its',
    "BG2118": '**The PRD Changelog-row refusal now holds with `sdlc.gateHost` set,',
    "BG2119": '**BG2119: US1480 and US1481 stamp a test their own',
    "BG2120": '**BG2120: the Claude Code plugin installs its skill from',
    "BG2121": '`sprint lane accept` no longer moves a unit Done',
    "BG2123": "**README's 6.3 cost paragraph names Cursor again.** It lists",
    "BG2124": '**The whole-suite lint advice names Verify forms the verifier',
    "BG2125": "**`small_change.py` reads a unit's declared paths once, normalised and",
    "BG2126": '**The PRD Changelog check no longer refuses a commit',
    "BG2127": "**BG2127: `lane review` names a high-risk unit's owed seats",
    "BG2128": '**BG2128: a light re-review of a repair that added',
    "BG2129": '**A `Delivers` field is read the way every other',
    "BG2130": '**BG2130: a run that staged nothing names no builder',
    "BG2131": "**BG2131: the reviewer-dispatch brief no longer names the builder's",
    "BG2132": 'The test suite no longer fails at random when',
    "BG2134": 'A `Provenance` stamp is read by its first word.',
    "BG2135": 'The shipped price table now lists Claude Opus 5.6',
    "BG2136": "An ended run's base now counts for a unit",
    "BG2137": 'story or bug that took the small-change path and',
    "BG2140": "A unit's base is now the one its latest",
    "BG2141": "`sprint plan` names a request that a unit's `Delivers`",
    "BG2142": "A project that holds text from outside it has every brief print",
    "BG2143": 'A small fix now closes only on the code',
    "BG2144": "`critic.py record` now warns when a verdict's reviewer model",
    "BG2145": '`small_change.py check`, and the transition that closes a small',
    "BG2146": '`sprint.py lane review` names exactly the seats a high-risk',
    "BG2147": "A release's evidence pack now names the changes that",
    "BG2148": '**BG2148: CI reuse no longer hides a red criterion',
    "BG2149": 'A unit in the top risk class now needs',
    "BG2150": 'A unit that took the small-change path and was',
    "BG2151": '**BG2151: the pages name the full release gate before',
    "BG2154": 'Tests hold three refusals on an unreadable record: a',
    "BG2156": 'The PRD, TRD and TSD name what this release',
    "BG2157": 'The warning about a review recorded with an unknown',
    "BG2158": 'Outside a run, `critic.py record` now counts `review.max_rounds` for',
    "BG2159": 'A release gate sent to the gate host with',
    "BG2162": 'No tag passes on a criterion that CI only',
    "BG2163": "A release's evidence pack names every close of a",
    "BG2164": 'A unit on the small-change path that a run',
    "BG2165": 'Two runs opened within the same second are read',
    "BG2168": 'Outside a run, an approval by a reviewer who',
    "BG2171": 'A unit that a run delivered still owes that',
    "BG2172": "`tools/remote-gate.sh push --release` records the gate host's green whatever",
    "BG2177": 'The small-change section of the sprint reference says which',
    "BG2181": '`review.reviewer_family: off` is refused, as the page says a',
    "BG2182": 'Every command that records a review takes `--reviewer-model`: `sprint.py',
    "BG2184": '`sprint.py lane review` no longer says that no review',
    "BG2186": '`transition.py set --verdict` warns of an unknown reviewer model',
    "BG2187": '`sprint.py lane review` no longer prints a brief command',
    "BG2188": '`critic.py record` and `artifact.py close` warn of an unknown',
    "US1047": '**`small_change.py start --unit ID` starts a small fix outside',
    "US1048": '**`small_change.py check --unit ID` says whether a change fits',
    "US1049": 'The review brief, `verify_ac.py revert-check --unit` and the line-coverage',
    "US1050": 'story or bug that took the small-change path now',
    "US1051": 'The small-change path is written down once. `reference-sprint.md` gains',
    "US1179": '**US1179: `verify_ac run --batch` resolves file-scoped vitest criteria from',
    "US1180": '**US1180: the release verify lane reads one vitest batch.**',
    "US1218": '**`critic.py brief` takes several units.** Repeat `--unit` to brief',
    "US1219": "**US1219: `sprint.py lane review` groups a wave's units into",
    "US1239": "**A recorded verdict states the reviewing agent's model and",
    "US1240": '`review.cross_family` now acts on high-risk units: under `block` the',
    "US1241": 'With `review.reviewer_family: different`, `critic.py brief` adds a REVIEWER DISPATCH',
    "US1242": 'The sprint report gains a Reviews by model family',
    "US1391": '**The lane brief and the review brief print text',
    "US1392": '**US1392: external provenance is confirmed before a unit enters',
    "US1393": "**US1393: refine carries a request's external provenance to every",
    "US1403": '**US1403: `sprint drive step` reads the host load before',
    "US1405": '**US1405: `verify_ac` names load as the probable cause of',
    "US1414": '**The sprint report records the harnesses its meter read.**',
    "US1415": '**The evidence page has a Harness column.** `sprint_report.py evidence`',
    "US1421": "**The harness page says why the skill's source sits",
    "US1466": '**US1466: `verify_ac lint` warns on a Verify line that',
    "US1467": '**US1467: the story template and the testing references steer',
    "US1468": '**US1468: the release verify lane runs only the criteria',
    "US1469": '**US1469: the release verify report names its mode, and',
    "US1470": '**US1470: a criterion red in the parallel pytest pass',
    "US1471": '**US1471: with CI reuse configured, `gate.py --release` records a',
    "US1472": '**US1472: the testing reference and the builder and reviewer',
    "US1473": '**US1473: CR0793 records its release verify lane before figure,',
    "US1474": '**A Claude Code plugin manifest and marketplace entry for',
    "US1475": '**An Agent Plugins 1.0 `plugin.json` and a Gemini CLI',
    "US1476": '**`tools/plugin_manifest_check.py` refuses a plugin manifest that disagrees with the',
    "US1477": '**US1477: one renderer turns each markdown agent source into',
    "US1478": '**US1478: `init` writes the rendered agents for the harnesses',
    "US1479": '**US1479: a fixture sprint project and a run-record check.**',
    "US1480": '**US1480: the Copilot CLI fixture sprint run is recorded',
    "US1481": '**US1481: the Codex fixture sprint run is recorded as',
    "US1482": '**US1482: the Cursor row of `docs/harnesses.md` is Grok Build.**',
    "US1483": '**`review.reviewer_family` and `review.cross_family` share one family table, and the',
}
#: The notes' lead must state the release's headline before anything else.
LEAD = "a small fix takes a short reviewed path, the release gate runs only what the changes reach"
#: Every config key the release adds, which the notes must name.
NEW_KEYS = ("small_change.max_production_files", "small_change.protected", "gate.full_verify_every",
            "gate.ci_reuse.enabled", "gate.ci_reuse.jobs", "gate.solo_retry_timeout_factor", "gate.flake_bug_after",
            "review.reviewer_family", "review.cross_family", "agents.harnesses",
            "sprint.drive_load_mode", "sprint.drive_load_threshold",
            "quality.refuse_whole_suite_verify", "quality.live_identifier_patterns",
            "quality.refuse_live_identifiers")
#: What both the notes and the upgrade page's section must say (AC2).
BOTH_SAY = ("Tag on `gate.py --release --full`", "External units need confirming",
            "--confirm-external <id>", "`small_change.py start --unit <id>`", "--reviewer-model",
            "More stories count as external, and their shell checks do not run", "`--allow-external`",
            "`sprint.py lane accept` holds a unit approved below its review depth",
            "Some sprint commands refuse more", "templates/agents/", "(BG2153, open)")
NOTES_SAY = (LEAD, "## Upgrading from 6.7.0", *BOTH_SAY, "No config key is retired.",
             "**The Agent Plugins and Gemini CLI install routes are untested.**",
             "**The rendered agents have not been run in their harnesses.**",
             "The JSON lane brief keeps those fields under one `project_text` key",
             "text pasted in with no stamp is read as the project's own words",
             *(f"`{key}`" for key in NEW_KEYS),
             "RPT0068", "RPT0069", "RPT0070", "RPT0071", "RPT0072", "RPT0073")
UPGRADE_SAYS = BOTH_SAY


def version_problems(package: dict, lock: dict, stamp: str) -> list[str]:
    """Why package.json, the lock's top and root-package versions and the stamp do not carry a
    release at or above 6.8.0."""
    version = package.get("version", "")
    problems = [] if _core(version) >= FLOOR else [f"package.json names {version}, below 6.8.0"]
    if lock.get("version") != version:
        problems.append("package-lock.json's top version is not package.json's")
    if (lock.get("packages") or {}).get("", {}).get("version") != version:
        problems.append("package-lock.json's root package is not package.json's")
    m = v651.SKILL_VERSION.search(stamp)
    if _core(m.group(1) if m else "") < FLOOR:
        problems.append(f"{STAMP} names a skill_version below 6.8.0")
    return problems


def section_problems(changelog: str, releases: str, pending: set[str]) -> list[str]:
    """Why the CHANGELOG's 6.8.0 section is not the cut's: no heading, no `## [6.7.0]` below it,
    `[Unreleased]` holding an entry, a folded phrase missing from the range or its fragment still
    pending, or the release record not written exactly once."""
    heading = HEADING_680.search(changelog)
    bound = HEADING_670.search(changelog, heading.end()) if heading else None
    if not bound:
        return ["the CHANGELOG has no `## [6.8.0]` section bounded by `## [6.7.0]`"]
    problems = []
    top = v651.UNRELEASED.search(changelog)
    nxt = changelog.find("\n## ", top.end()) if top else -1
    if not top or changelog[top.end():nxt].strip():
        problems.append("`[Unreleased]` is missing or holds an entry")
    body = _flat(changelog[heading.end():bound.start()])
    for unit, phrase in FOLDED.items():
        if _flat(phrase) not in body:
            problems.append(f"the 6.8.0 section does not carry {unit}'s fragment")
        if unit in pending:
            problems.append(f"changelog.d/{unit}.md is still pending")
    problems += [f"the 6.8.0 section still carries {unit}'s replaced entry"
                 for unit, phrase in REPLACED.items() if _flat(phrase) in body]
    cut = [ln for ln in releases.splitlines() if ln.strip()
           and json.loads(ln).get("version") == "6.8.0"]
    if len(cut) != 1:
        problems.append(f"{RELEASES} holds {len(cut)} 6.8.0 records, not one")
    return problems


def notes_problems(notes: str, changelog: str) -> list[str]:
    """Why the 6.8.0 notes are not the cut's: not linking the 6.8.0 section, a lead not stating
    the release headline, a `NOTES_SAY` phrase missing, or not exactly one count line."""
    heading = HEADING_680.search(changelog)
    problems = []
    if not heading or check_links.slug(heading.group(0)[3:]) not in \
            v651.CHANGELOG_LINK.findall(notes):
        problems.append("the notes do not link the CHANGELOG's 6.8.0 section")
    if _flat(LEAD) not in _flat(notes.split("\n## ", 1)[0]):
        problems.append("the notes' lead does not state the release headline")
    problems += [f"the notes do not say {p!r}" for p in NOTES_SAY if _flat(p) not in _flat(notes)]
    if len(NOTES_COUNT.findall(notes)) != 1:
        problems.append("the notes do not carry exactly one v6.8.0 count line")
    return problems


def upgrade_problems(page: str) -> list[str]:
    """Why the upgrade page has no `From 6.7.0 to 6.8.0` section directly above the 6.7.0 one,
    or one leaving out an `UPGRADE_SAYS` phrase."""
    froms = re.findall(r"(?m)^### (From \S+ to \S+)\s*$", page)
    if "From 6.7.0 to 6.8.0" not in froms:
        return ["the upgrade page has no `From 6.7.0 to 6.8.0` section"]
    at = froms.index("From 6.7.0 to 6.8.0")
    problems = [] if froms[at + 1:at + 2] == ["From 6.6.3 to 6.7.0"] else \
        ["the 6.8.0 section is not directly above the 6.7.0 one"]
    start = page.index("### From 6.7.0 to 6.8.0")
    end = page.find("\n### ", start + 1)
    section = _flat(page[start:end if end != -1 else len(page)])
    return problems + [f"the 6.8.0 section does not say {p!r}" for p in UPGRADE_SAYS
                       if _flat(p) not in section]


def breaking_problems(changelog: str) -> list[str]:
    """Why the notes would hide a breaking change: the 6.8.0 section lists one they do not head."""
    heading = HEADING_680.search(changelog)
    bound = HEADING_670.search(changelog, heading.end()) if heading else None
    if not bound:
        return ["the CHANGELOG has no 6.8.0 section to read"]
    return ["the 6.8.0 section lists a Breaking change the notes deny"] if re.search(
        r"^### Breaking", changelog[heading.end():bound.start()], re.M) else []


def disclosure_problems(notes: str, page: str) -> list[str]:
    """Why the known-issues page does not carry one count line agreeing with the notes'."""
    counted, listed = NOTES_COUNT.findall(notes), v651.PAGE_COUNT.findall(page)
    if len(listed) != 1 or counted != listed:
        return [f"{PAGE} lists {listed}, the notes disclose {counted}"]
    return []


def cut_page() -> tuple[str | None, str]:
    """The known-issues page at the v6.8.0 tag, else the working tree's while package.json is
    6.8.0, else None with the reason."""
    if _git("rev-parse", "-q", "--verify", f"refs/tags/{TAG}^{{commit}}").returncode == 0:
        return _git("show", f"{TAG}:{PAGE}").stdout, f"the {TAG} tag"
    if _core(release()) > FLOOR:
        return None, f"the {TAG} tag is not in this copy and package.json is {release()}"
    return _read(PAGE), "the working tree"


def spec_problems(pages: dict[str, str]) -> list[str]:
    """Why a spec does not read 6.8.0: its Version field or Coverage baseline below 6.8.0, the
    PRD's inventory Baseline below it, or no revision row naming US1485."""
    problems = []
    for rel, text in pages.items():
        field = VERSION_FIELD.search(text)
        if _core(field.group(1) if field else "") < FLOOR:
            problems.append(f"{rel}'s Version is below 6.8.0")
        found = v65.COVERAGE.findall(text)
        if len(found) != 1 or _core(found[0][0]) < FLOOR:
            problems.append(f"{rel}'s Coverage reads {found}, not one at or above v6.8.0")
        if rel.endswith("prd.md"):
            base = v65.BASELINE_LINE.findall(text)
            if len(base) != 1 or _core(base[0][0]) < FLOOR:
                problems.append(f"{rel}'s inventory Baseline reads {base}")
        if not re.search(r"^\|[^\n]*\bUS1485\b", text, re.M):
            problems.append(f"{rel} has no revision row naming US1485")
    return problems


class ReleaseCutTests(unittest.TestCase):

    def test_every_version_home_and_the_section_name_680(self) -> None:
        """AC1. Mutants: package.json, the lock's root and the stamp at 6.7.0; the section
        unbounded; an entry in `[Unreleased]`; a folded phrase gone or pending; a replaced
        entry back; the record doubled."""
        package, lock = json.loads(_read("package.json")), json.loads(_read("package-lock.json"))
        stamp, releases = _read(STAMP), _read(RELEASES)
        changelog, pending = _read("CHANGELOG.md"), v651.pending_fragments()
        self.assertEqual([], version_problems(package, lock, stamp))
        self.assertEqual([], section_problems(changelog, releases, pending))
        for manifest in (".claude-plugin/plugin.json", ".claude-plugin/marketplace.json",
                         "plugin.json", "gemini-extension.json"):
            with self.subTest(manifest=manifest):
                self.assertIn(f'"version": "{package["version"]}"', _read(manifest))

        self.assertIn("package.json names 6.7.0, below 6.8.0",
                      version_problems(dict(package, version="6.7.0"), lock, stamp))
        split = json.loads(json.dumps(lock))
        split["packages"][""]["version"] = "6.7.0"
        self.assertEqual(["package-lock.json's root package is not package.json's"],
                         version_problems(package, split, stamp))
        self.assertEqual([f"{STAMP} names a skill_version below 6.8.0"], version_problems(
            package, lock, v651.SKILL_VERSION.sub('skill_version: "6.7.0"', stamp)))

        self.assertEqual(["the CHANGELOG has no `## [6.8.0]` section bounded by `## [6.7.0]`"],
                         section_problems(HEADING_670.sub("## [6.7.0-x] - ", changelog),
                                          releases, pending))
        top = v651.UNRELEASED.search(changelog).group(0)
        self.assertEqual(["`[Unreleased]` is missing or holds an entry"], section_problems(
            changelog.replace(top, f"{top}\n\n- an entry", 1), releases, pending))
        start = HEADING_680.search(changelog).end()
        end = HEADING_670.search(changelog).start()
        for unit, phrase in FOLDED.items():
            with self.subTest(unit=unit):
                gone = changelog[:start] + "\n\n" + _flat(changelog[start:end]).replace(
                    _flat(phrase), "") + "\n\n" + changelog[end:]
                self.assertEqual([f"the 6.8.0 section does not carry {unit}'s fragment"],
                                 section_problems(gone, releases, pending))
                self.assertEqual([f"changelog.d/{unit}.md is still pending"],
                                 section_problems(changelog, releases, pending | {unit}))
        for unit, phrase in REPLACED.items():
            with self.subTest(replaced=unit):
                self.assertEqual([f"the 6.8.0 section still carries {unit}'s replaced entry"],
                                 section_problems(f"{changelog[:end]}- {phrase}\n\n{changelog[end:]}",
                                                  releases, pending))
        record = next(ln for ln in releases.splitlines() if '"version": "6.8.0"' in ln)
        self.assertEqual([f"{RELEASES} holds 2 6.8.0 records, not one"],
                         section_problems(changelog, f"{releases}{record}\n", pending))

    def test_the_notes_and_pins_name_680(self) -> None:
        """AC2. Mutants: an install pin at v6.7.0; the notes unlinked, their lead without the
        release headline, a phrase gone or the count doubled; the upgrade section missing,
        moved or leaving out a phrase it owes; the page's count disagreeing with the notes'."""
        version = release()
        self.assertGreaterEqual(_core(version), FLOOR)
        pages = {rel: _read(rel) for rel in v66.PIN_PAGES}
        notes, changelog, upgrade = _read(NOTES), _read("CHANGELOG.md"), _read(UPGRADE)
        self.assertEqual([], v65.pin_problems(pages, version))
        self.assertEqual([], notes_problems(notes, changelog))
        self.assertEqual([], upgrade_problems(upgrade))
        self.assertEqual([], breaking_problems(changelog))
        self.assertEqual(["the 6.8.0 section lists a Breaking change the notes deny"],
                         breaking_problems(HEADING_680.sub(
                             lambda m: m.group(0) + "\n\n### Breaking\n\n- a key", changelog)))

        ent = "docs/enterprise.md"
        self.assertIn(f"{ent} pins --version v6.7.0, not v{version}", v65.pin_problems(
            dict(pages, **{ent: pages[ent].replace(f"--version v{version}", "--version v6.7.0")}),
            version))
        self.assertIn("the notes do not link the CHANGELOG's 6.8.0 section",
                      notes_problems(notes.replace("#680---", "#unreleased-"), changelog))
        self.assertEqual(["the notes' lead does not state the release headline"], notes_problems(
            notes.replace("a small fix takes", "a small fix skips", 1) + f"\n{LEAD}\n",
            changelog))
        count = NOTES_COUNT.search(notes).group(0)
        for phrase in NOTES_SAY[1:]:
            with self.subTest(phrase=phrase):
                self.assertIn(_flat(phrase), _flat(notes))
                self.assertEqual([f"the notes do not say {phrase!r}"], notes_problems(
                    _flat(notes).replace(_flat(phrase), "") + f"\n{count}", changelog))
        self.assertEqual(["the notes do not carry exactly one v6.8.0 count line"],
                         notes_problems(notes.replace(count, f"{count}\n{count}"), changelog))

        self.assertEqual(["the upgrade page has no `From 6.7.0 to 6.8.0` section"],
                         upgrade_problems(upgrade.replace("From 6.7.0 to 6.8.0", "To 6.8.0")))
        start, end = upgrade.index("### From 6.7.0 to 6.8.0"), upgrade.index("### From 6.6.3 to 6.7.0")
        after = upgrade.index("### From 6.6.2 to 6.6.3")
        moved = upgrade[:start] + upgrade[end:after] + upgrade[start:end] + upgrade[after:]
        self.assertEqual(["the 6.8.0 section is not directly above the 6.7.0 one"],
                         upgrade_problems(moved))
        head = "### From 6.7.0 to 6.8.0\n"
        for phrase in UPGRADE_SAYS:
            with self.subTest(upgrade=phrase):
                section = _flat(upgrade[start + len(head):end])
                self.assertIn(_flat(phrase), section)
                cut = upgrade[:start] + head + "\n" + section.replace(_flat(phrase), "") + \
                    "\n\n" + upgrade[end:]
                self.assertEqual([f"the 6.8.0 section does not say {phrase!r}"],
                                 upgrade_problems(cut))

        page, how = cut_page()
        if page is None:
            self.skipTest(how)
        self.assertEqual([], disclosure_problems(notes, page), how)
        listed = v651.PAGE_COUNT.search(page).group(0)
        self.assertEqual(1, len(disclosure_problems(notes, page.replace(listed, "1 findings: "
                                                                        "0 Medium, 1 Low."))))

    def test_the_specs_read_680(self) -> None:
        """AC3. Mutants: each spec's Version and Coverage back at 6.7.0, the PRD's Baseline back
        at 6.7.0, and the US1485 row gone."""
        pages = {rel: _read(rel) for rel in SPECS}
        self.assertEqual([], spec_problems(pages))
        for rel, text in pages.items():
            with self.subTest(rel=rel):
                field = VERSION_FIELD.search(text).group(0)
                old = text.replace(field, re.sub(r"\S+$", "6.7.0", field), 1)
                self.assertEqual([f"{rel}'s Version is below 6.8.0"],
                                 spec_problems({rel: old}))
                cov = v65.COVERAGE.search(text)
                stale = text.replace(cov.group(0), cov.group(0).replace(cov.group(1), "6.7.0"))
                self.assertIn(f"{rel}'s Coverage reads [('6.7.0', '{cov.group(2)}')], not one at "
                              "or above v6.8.0", spec_problems({rel: stale}))
                self.assertEqual([f"{rel}'s Coverage reads {[cov.groups()] * 2}, not one at or "
                                  "above v6.8.0"], spec_problems({rel: f"{text}\n{cov.group(0)}"}))
                self.assertEqual([f"{rel} has no revision row naming US1485"],
                                 spec_problems({rel: text.replace("US1485", "US0000")}))
        # The baseline as it reads now, so a later cut's bump does not leave this mutant unapplied.
        prd = SPECS[0]
        base = v65.BASELINE_LINE.search(pages[prd])
        self.assertIn(f"{prd}'s inventory Baseline reads [('6.7.0', '{base.group(2)}')]",
                      spec_problems({prd: pages[prd].replace(
                          base.group(0), base.group(0).replace(f"v{base.group(1)}", "v6.7.0"))}))


if __name__ == "__main__":
    unittest.main()
