"""US1439: v6.6.2 is cut through the shipped release path.

Each check returns its problems and is run on a mutated copy it must refuse. Each stays true
after later releases, because `gate.py --release` runs every story's Verify at each cut: the
versions are read as at or above 6.6.2, the CHANGELOG range is bounded by the `## [6.6.1]`
heading, the install pins are held to the release package.json declares, and the known-issues
page is judged at the v6.6.2 tag once it exists, else in the working tree while package.json is
6.6.2. A copy without the tag whose package.json has moved past 6.6.2 skips that one check.
Every fragment the cut commit deleted is read from the commit's parent and must sit whole in the
6.6.2 range (BG1996), so the check needs the repository's history, not a shallow copy.

The helpers come from the 6.6.0 cut's module, as the 6.6.1 cut's module reuses them.

Run from the repo root:
    python3 -m pytest tools/tests/test_lean_release_cut_v662.py
"""
# test-census-subject: docs/known-issues.md
from __future__ import annotations

import importlib.util
import json
import re
import subprocess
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
v66 = _load("_cut_v662_v66", REPO / "tools" / "tests" / "test_lean_release_cut_v66.py")
v651, v65 = v66.v651, v66.v65
_core, _read, _flat, _git = v66._core, v66._read, v66._flat, v66._git
release, check_links = v66.release, v66.check_links

FLOOR = (6, 6, 2)
TAG = "v6.6.2"
NOTES = "docs/release-notes-v6.6.2.md"
PAGE = "docs/known-issues.md"
UPGRADE = "docs/existing-users.md"
RELEASES = "sdlc-studio/reports/releases.jsonl"
STAMP = "sdlc-studio/.version"
SPECS = ("sdlc-studio/prd.md", "sdlc-studio/trd.md", "sdlc-studio/tsd.md")
HEADING_662 = re.compile(r"^## \[6\.6\.2\] - \d{4}-\d{2}-\d{2}$", re.M)
HEADING_661 = re.compile(r"^## \[6\.6\.1\] - ", re.M)
NOTES_COUNT = re.compile(r"^\*\*v6\.6\.2 discloses (\d+) open defects: (\d+) Medium, (\d+) "
                         r"Low\.\*\*$", re.M)
VERSION_FIELD = re.compile(r"^(?:> )?\*\*Version:\*\* (\S+)", re.M)
#: A phrase from fragments the cut folds, one per run since v6.6.1, which must sit in the 6.6.2
#: range: RUN-01M9FYJY, RUN-01M9G9F2, RUN-01M9J4FZ, RUN-01M9N1TC, RUN-01M9RZ6R, RUN-01M9SYPR.
FOLDED = {
    "BG1872": "no longer puts backticks inside a typed autolink of any URI scheme",
    "BG1869": "only the field's own line",
    "US1438": "appends a corrected spend for a sealed run",
    "BG1884": "`lessons add --global` now writes a lesson whose text quotes",
    "BG1967": "A Done story moved to any status that is not terminal",
    "BG1970": "The review-currency carve-out no longer excuses a close-owned key",
}
#: How many fragments the cut commit deleted, so a reader returning none cannot pass vacuously.
FOLDED_COUNT = 138
SECTION_MARKER = re.compile(r"\A\s*<!--\s*section:[^>]*-->\s*")
#: Entries reworded in the 6.6.2 section after the cut, each as (the fragment's words, the words
#: that replaced them): BG1984 reworded BG1904's account of where the meter looks.
AMENDED = {
    "changelog.d/BG1904.md": (
        "wherever the harness filed it,",
        "in the repository's folder of the harness store or any folder of the store whose "
        "session works under the repository,"),
}
#: The notes' lead must state the release's headline before anything else.
LEAD = "a story is asked the Definition of Ready on every path to Ready or Done"
#: What both the notes and the upgrade page's 6.6.2 section must say (AC2): the Ready hold and
#: its two exits, the forced reopen and where it is recorded, the three fields a bug now needs,
#: and the variable that points the meter at the live transcript.
BOTH_SAY = ("`sprint.breakdown: judgement`", "`--force`", "`Forced-override`",
            "`--summary`, `--steps` and `--fix`", "`SDLC_STUDIO_TRANSCRIPTS`", "NOT MEASURED")
NOTES_SAY = (LEAD, "## Upgrading from 6.6.1", *BOTH_SAY, "spend-correction record",
             "RUN-01M9FYJY", "RUN-01M9G9F2", "RUN-01M9J4FZ", "RUN-01M9N1TC", "RUN-01M9RZ6R",
             "RUN-01M9SYPR")
UPGRADE_SAYS = BOTH_SAY


def version_problems(package: dict, lock: dict, stamp: str) -> list[str]:
    """Why package.json, the lock's top and root-package versions and the stamp do not carry a
    release at or above 6.6.2."""
    version = package.get("version", "")
    problems = [] if _core(version) >= FLOOR else [f"package.json names {version}, below 6.6.2"]
    if lock.get("version") != version:
        problems.append("package-lock.json's top version is not package.json's")
    if (lock.get("packages") or {}).get("", {}).get("version") != version:
        problems.append("package-lock.json's root package is not package.json's")
    m = v651.SKILL_VERSION.search(stamp)
    if _core(m.group(1) if m else "") < FLOOR:
        problems.append(f"{STAMP} names a skill_version below 6.6.2")
    return problems


def section_problems(changelog: str, releases: str, pending: set[str]) -> list[str]:
    """Why the CHANGELOG's 6.6.2 section is not the cut's: no heading, no `## [6.6.1]` below it,
    `[Unreleased]` holding an entry, a folded phrase missing from the range or its fragment still
    pending, or the release record not written exactly once."""
    heading = HEADING_662.search(changelog)
    bound = HEADING_661.search(changelog, heading.end()) if heading else None
    if not bound:
        return ["the CHANGELOG has no `## [6.6.2]` section bounded by `## [6.6.1]`"]
    problems = []
    top = v651.UNRELEASED.search(changelog)
    nxt = changelog.find("\n## ", top.end()) if top else -1
    if not top or changelog[top.end():nxt].strip():
        problems.append("`[Unreleased]` is missing or holds an entry")
    body = _flat(changelog[heading.end():bound.start()])
    for unit, phrase in FOLDED.items():
        if _flat(phrase) not in body:
            problems.append(f"the 6.6.2 section does not carry {unit}'s fragment")
        if unit in pending:
            problems.append(f"changelog.d/{unit}.md is still pending")
    cut = [ln for ln in releases.splitlines() if ln.strip()
           and json.loads(ln).get("version") == "6.6.2"]
    if len(cut) != 1:
        problems.append(f"{RELEASES} holds {len(cut)} 6.6.2 records, not one")
    return problems


def cut_commit() -> str:
    """The commit that added the `## [6.6.2]` heading to CHANGELOG.md: the cut, oldest first."""
    found = _git("log", "--format=%H", "-S## [6.6.2]", "--", "CHANGELOG.md").stdout.split()
    return found[-1] if found else ""


def folded_fragments(cut: str) -> dict[str, str]:
    """Each fragment `cut` deleted from changelog.d/, by its path, as its flattened entry text
    read from the cut's parent, the section marker dropped and any `AMENDED` rewording applied."""
    paths = _git("show", "--name-only", "--diff-filter=D", "--no-renames", "--format=", cut,
                 "--", "changelog.d/").stdout.split()
    out = subprocess.run(["git", "-C", str(REPO), "cat-file", "--batch"],
                         input="".join(f"{cut}^:{p}\n" for p in paths).encode(),
                         capture_output=True, env=v651.gitutil.git_env(), timeout=120,
                         check=False).stdout
    fragments, at = {}, 0
    for path in paths:
        end = out.index(b"\n", at)
        size = int(out[at:end].split()[2])
        fragments[path] = _flat(SECTION_MARKER.sub("", out[end + 1:end + 1 + size].decode()))
        at = end + 1 + size + 1
    for path, (old, new) in AMENDED.items():
        if fragments.get(path, "").count(old) != 1:
            raise AssertionError(f"AMENDED's words for {path} are not in the fragment once")
        fragments[path] = fragments[path].replace(old, new)
    return fragments


def folded_forms(path: str, text: str) -> tuple[str, str]:
    """The fragment's text as written, and with the ` (<unit>)` attribution the cut may add
    before its closing full stop."""
    unit = Path(path).stem
    return text, (f"{text[:-1]} ({unit})." if text.endswith(".") else text)


def fragment_problems(changelog: str, fragments: dict[str, str]) -> list[str]:
    """Why a fragment the cut folded is not in the CHANGELOG's 6.6.2 range: each fragment whose
    text, as written or with its unit's attribution before the closing full stop, is absent."""
    heading = HEADING_662.search(changelog)
    bound = HEADING_661.search(changelog, heading.end()) if heading else None
    if not bound:
        return ["the CHANGELOG has no `## [6.6.2]` section bounded by `## [6.6.1]`"]
    body = _flat(changelog[heading.end():bound.start()])
    return [f"the 6.6.2 section does not carry {path}'s text"
            for path, text in fragments.items()
            if not any(form in body for form in folded_forms(path, text))]


def notes_problems(notes: str, changelog: str) -> list[str]:
    """Why the 6.6.2 notes are not the cut's: not linking the 6.6.2 section, a lead not stating
    the Definition of Ready hold, a `NOTES_SAY` phrase missing, or not exactly one count line."""
    heading = HEADING_662.search(changelog)
    problems = []
    if not heading or check_links.slug(heading.group(0)[3:]) not in \
            v651.CHANGELOG_LINK.findall(notes):
        problems.append("the notes do not link the CHANGELOG's 6.6.2 section")
    if _flat(LEAD) not in _flat(notes.split("\n## ", 1)[0]):
        problems.append("the notes' lead does not state the Definition of Ready hold")
    problems += [f"the notes do not say {p!r}" for p in NOTES_SAY if _flat(p) not in _flat(notes)]
    if len(NOTES_COUNT.findall(notes)) != 1:
        problems.append("the notes do not carry exactly one v6.6.2 count line")
    return problems


def upgrade_problems(page: str) -> list[str]:
    """Why the upgrade page has no `From 6.6.1 to 6.6.2` section directly above the 6.6.1 one,
    or one leaving out an `UPGRADE_SAYS` phrase."""
    froms = re.findall(r"(?m)^### (From \S+ to \S+)\s*$", page)
    if "From 6.6.1 to 6.6.2" not in froms:
        return ["the upgrade page has no `From 6.6.1 to 6.6.2` section"]
    at = froms.index("From 6.6.1 to 6.6.2")
    problems = [] if froms[at + 1:at + 2] == ["From 6.6.0 to 6.6.1"] else \
        ["the 6.6.2 section is not directly above the 6.6.1 one"]
    start = page.index("### From 6.6.1 to 6.6.2")
    end = page.find("\n### ", start + 1)
    section = _flat(page[start:end if end != -1 else len(page)])
    return problems + [f"the 6.6.2 section does not say {p!r}" for p in UPGRADE_SAYS
                       if _flat(p) not in section]


def disclosure_problems(notes: str, page: str) -> list[str]:
    """Why the known-issues page does not carry one count line agreeing with the notes'."""
    counted, listed = NOTES_COUNT.findall(notes), v651.PAGE_COUNT.findall(page)
    if len(listed) != 1 or counted != listed:
        return [f"{PAGE} lists {listed}, the notes disclose {counted}"]
    return []


def cut_page() -> tuple[str | None, str]:
    """The known-issues page at the v6.6.2 tag, else the working tree's while package.json is
    6.6.2, else None with the reason."""
    if _git("rev-parse", "-q", "--verify", f"refs/tags/{TAG}^{{commit}}").returncode == 0:
        return _git("show", f"{TAG}:{PAGE}").stdout, f"the {TAG} tag"
    if _core(release()) > FLOOR:
        return None, f"the {TAG} tag is not in this copy and package.json is {release()}"
    return _read(PAGE), "the working tree"


def spec_problems(pages: dict[str, str]) -> list[str]:
    """Why a spec does not read 6.6.2: its Version field or Coverage baseline below 6.6.2, the
    PRD's inventory Baseline below it, or no revision row naming US1439."""
    problems = []
    for rel, text in pages.items():
        field = VERSION_FIELD.search(text)
        if _core(field.group(1) if field else "") < FLOOR:
            problems.append(f"{rel}'s Version is below 6.6.2")
        found = v65.COVERAGE.findall(text)
        if len(found) != 1 or _core(found[0][0]) < FLOOR:
            problems.append(f"{rel}'s Coverage reads {found}, not one at or above v6.6.2")
        if rel.endswith("prd.md"):
            base = v65.BASELINE_LINE.findall(text)
            if len(base) != 1 or _core(base[0][0]) < FLOOR:
                problems.append(f"{rel}'s inventory Baseline reads {base}")
        if not re.search(r"^\|[^\n]*\bUS1439\b", text, re.M):
            problems.append(f"{rel} has no revision row naming US1439")
    return problems


class ReleaseCutTests(unittest.TestCase):

    def test_every_version_home_and_the_section_name_662(self) -> None:
        """AC1. Mutants: package.json, the lock's root and the stamp at 6.6.1; the section
        unbounded; an entry in `[Unreleased]`; a folded phrase gone or pending; the record
        doubled."""
        package, lock = json.loads(_read("package.json")), json.loads(_read("package-lock.json"))
        stamp, releases = _read(STAMP), _read(RELEASES)
        changelog, pending = _read("CHANGELOG.md"), v651.pending_fragments()
        self.assertEqual([], version_problems(package, lock, stamp))
        self.assertEqual([], section_problems(changelog, releases, pending))

        self.assertIn("package.json names 6.6.1, below 6.6.2",
                      version_problems(dict(package, version="6.6.1"), lock, stamp))
        split = json.loads(json.dumps(lock))
        split["packages"][""]["version"] = "6.6.1"
        self.assertEqual(["package-lock.json's root package is not package.json's"],
                         version_problems(package, split, stamp))
        self.assertEqual([f"{STAMP} names a skill_version below 6.6.2"], version_problems(
            package, lock, v651.SKILL_VERSION.sub('skill_version: "6.6.1"', stamp)))

        self.assertEqual(["the CHANGELOG has no `## [6.6.2]` section bounded by `## [6.6.1]`"],
                         section_problems(HEADING_661.sub("## [6.6.1-x] - ", changelog),
                                          releases, pending))
        top = v651.UNRELEASED.search(changelog).group(0)
        self.assertEqual(["`[Unreleased]` is missing or holds an entry"], section_problems(
            changelog.replace(top, f"{top}\n\n- an entry", 1), releases, pending))
        start = HEADING_662.search(changelog).end()
        end = HEADING_661.search(changelog).start()
        for unit, phrase in FOLDED.items():
            with self.subTest(unit=unit):
                gone = changelog[:start] + "\n\n" + _flat(changelog[start:end]).replace(
                    _flat(phrase), "") + "\n\n" + changelog[end:]
                self.assertEqual([f"the 6.6.2 section does not carry {unit}'s fragment"],
                                 section_problems(gone, releases, pending))
                self.assertEqual([f"changelog.d/{unit}.md is still pending"],
                                 section_problems(changelog, releases, pending | {unit}))
        record = next(ln for ln in releases.splitlines() if '"version": "6.6.2"' in ln)
        self.assertEqual([f"{RELEASES} holds 2 6.6.2 records, not one"],
                         section_problems(changelog, f"{releases}{record}\n", pending))

    def test_every_folded_fragment_sits_in_the_662_range(self) -> None:
        """BG1996 AC1. Every one of the 138 fragments the cut deleted sits in the 6.6.2 range.
        Mutants: each fragment's text removed from the range, one at a time; one moved below
        `## [6.6.1]`; the range unbounded."""
        cut = cut_commit()
        self.assertTrue(cut, "no commit added `## [6.6.2]` to CHANGELOG.md in this history")
        fragments = folded_fragments(cut)
        self.assertEqual(FOLDED_COUNT, len(fragments), f"{cut} deleted {len(fragments)} fragments")
        changelog = _read("CHANGELOG.md")
        self.assertEqual([], fragment_problems(changelog, fragments))
        start = HEADING_662.search(changelog).end()
        end = HEADING_661.search(changelog).start()
        body = _flat(changelog[start:end])
        for path, text in fragments.items():
            with self.subTest(fragment=path):
                gone = body
                for form in folded_forms(path, text):
                    gone = gone.replace(form, "")
                self.assertNotEqual(body, gone)
                self.assertEqual([f"the 6.6.2 section does not carry {path}'s text"],
                                 fragment_problems(changelog[:start] + "\n\n" + gone + "\n\n"
                                                   + changelog[end:], fragments))
        # A fragment moved below `## [6.6.1]` is still missing from the 6.6.2 range.
        path, text = next(iter(fragments.items()))
        moved = body
        for form in folded_forms(path, text):
            moved = moved.replace(form, "")
        self.assertEqual([f"the 6.6.2 section does not carry {path}'s text"], fragment_problems(
            changelog[:start] + "\n\n" + moved + "\n\n" + changelog[end:] + f"\n- {text}\n",
            fragments))
        self.assertEqual(["the CHANGELOG has no `## [6.6.2]` section bounded by `## [6.6.1]`"],
                         fragment_problems(HEADING_661.sub("## [6.6.1-x] - ", changelog),
                                           fragments))

    def test_the_notes_and_pins_name_662(self) -> None:
        """AC2. Mutants: an install pin at v6.6.1; the notes unlinked, their lead without the
        Definition of Ready hold, a phrase gone or the count doubled; the upgrade section missing,
        moved or leaving out a phrase it owes; the page's count disagreeing with the notes'."""
        version = release()
        self.assertGreaterEqual(_core(version), FLOOR)
        pages = {rel: _read(rel) for rel in v66.PIN_PAGES}
        notes, changelog, upgrade = _read(NOTES), _read("CHANGELOG.md"), _read(UPGRADE)
        self.assertEqual([], v65.pin_problems(pages, version))
        self.assertEqual([], notes_problems(notes, changelog))
        self.assertEqual([], upgrade_problems(upgrade))

        ent = "docs/enterprise.md"
        self.assertIn(f"{ent} pins --version v6.6.1, not v{version}", v65.pin_problems(
            dict(pages, **{ent: pages[ent].replace(f"--version v{version}", "--version v6.6.1")}),
            version))
        self.assertIn("the notes do not link the CHANGELOG's 6.6.2 section",
                      notes_problems(notes.replace("#662---", "#unreleased-"), changelog))
        self.assertEqual(["the notes' lead does not state the Definition of Ready hold"], notes_problems(
            notes.replace("a story is asked", "a story is not asked", 1) + f"\n{LEAD}\n",
            changelog))
        count = NOTES_COUNT.search(notes).group(0)
        for phrase in NOTES_SAY[1:]:
            with self.subTest(phrase=phrase):
                self.assertIn(_flat(phrase), _flat(notes))
                self.assertEqual([f"the notes do not say {phrase!r}"], notes_problems(
                    _flat(notes).replace(_flat(phrase), "") + f"\n{count}", changelog))
        self.assertEqual(["the notes do not carry exactly one v6.6.2 count line"],
                         notes_problems(notes.replace(count, f"{count}\n{count}"), changelog))

        self.assertEqual(["the upgrade page has no `From 6.6.1 to 6.6.2` section"],
                         upgrade_problems(upgrade.replace("From 6.6.1 to 6.6.2", "To 6.6.2")))
        start, end = upgrade.index("### From 6.6.1 to 6.6.2"), upgrade.index("### From 6.6.0 to 6.6.1")
        after = upgrade.index("### From 6.5.1 to 6.6.0")
        moved = upgrade[:start] + upgrade[end:after] + upgrade[start:end] + upgrade[after:]
        self.assertEqual(["the 6.6.2 section is not directly above the 6.6.1 one"],
                         upgrade_problems(moved))
        head = "### From 6.6.1 to 6.6.2\n"
        for phrase in UPGRADE_SAYS:
            with self.subTest(upgrade=phrase):
                section = _flat(upgrade[start + len(head):end])
                self.assertIn(_flat(phrase), section)
                cut = upgrade[:start] + head + "\n" + section.replace(_flat(phrase), "") + \
                    "\n\n" + upgrade[end:]
                self.assertEqual([f"the 6.6.2 section does not say {phrase!r}"],
                                 upgrade_problems(cut))

        page, how = cut_page()
        if page is None:
            self.skipTest(how)
        self.assertEqual([], disclosure_problems(notes, page), how)
        listed = v651.PAGE_COUNT.search(page).group(0)
        self.assertEqual(1, len(disclosure_problems(notes, page.replace(listed, "1 findings: "
                                                                        "0 Medium, 1 Low."))))

    def test_the_specs_read_662(self) -> None:
        """AC3. Mutants: each spec's Version and Coverage back at 6.6.1, the PRD's Baseline back
        at 6.6.1, and the US1439 row gone."""
        pages = {rel: _read(rel) for rel in SPECS}
        self.assertEqual([], spec_problems(pages))
        for rel, text in pages.items():
            with self.subTest(rel=rel):
                field = VERSION_FIELD.search(text).group(0)
                old = text.replace(field, re.sub(r"\S+$", "6.6.1", field), 1)
                self.assertEqual([f"{rel}'s Version is below 6.6.2"],
                                 spec_problems({rel: old}))
                # The next minor as it reads now, so a later cut's bump does not fail this mutant.
                cov = v65.COVERAGE.search(text)
                stale = text.replace(cov.group(0), cov.group(0).replace(cov.group(1), "6.6.1"))
                self.assertIn(f"{rel}'s Coverage reads [('6.6.1', '{cov.group(2)}')], not one "
                              "at or above v6.6.2", spec_problems({rel: stale}))
                self.assertEqual([f"{rel} has no revision row naming US1439"],
                                 spec_problems({rel: text.replace("US1439", "US0000")}))
        # The baseline as it reads now, so a later cut's bump does not leave this mutant unapplied.
        prd = SPECS[0]
        base = v65.BASELINE_LINE.search(pages[prd])
        self.assertIn(f"{prd}'s inventory Baseline reads [('6.6.1', '{base.group(2)}')]",
                      spec_problems({prd: pages[prd].replace(
                          base.group(0), base.group(0).replace(f"v{base.group(1)}", "v6.6.1"))}))


if __name__ == "__main__":
    unittest.main()
