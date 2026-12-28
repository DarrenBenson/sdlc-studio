"""BG2203: a field that decides what may run, how closely a unit is reviewed or whether it may move
is read from the unit's header, and no title or body supplies it. Driven through the shipped
commands in a throwaway project, with an ordinary title as the control beside each."""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/sdlc_md.py
from __future__ import annotations

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
import pytest  # noqa: E402

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))
from lib import risk_class, run_state, sdlc_md  # noqa: E402

DOT = " \u00b7 "
WORDS = "Marker words of the request"
SEAT = ("<!-- role: qa -->\n# Sam - QA amigo\n\ncharter\n\n## Lens\n\nx\n\n## Pushes Back When\n\n"
        "x\n\n## Shadow\n\nx\n")


def _cli(root: Path, script: str, *args: str) -> subprocess.CompletedProcess:
    at = ["--root", str(root)]      # verify_ac.py takes it ahead of its command
    argv = [*at, *args] if script == "verify_ac.py" else [*args, *at]
    return subprocess.run([sys.executable, "-B", str(SCRIPTS / script), *argv],
                          capture_output=True, text=True, timeout=300, cwd=root,
                          env=gitutil.git_env(), check=False)


@contextlib.contextmanager
def _project(title: str = "Export", stamp: str = "external", body: str = "", more: str = ""):
    """A committed project of one story, US0001, whose shell criterion leaves `RAN` behind it and
    passes only with the change made since the base commit."""
    with tempfile.TemporaryDirectory() as d:
        root = Path(d) / "p"

        def write(rel: str, text: str) -> None:
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")

        def git(*args: str) -> str:
            return subprocess.run(
                ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args], cwd=root,
                check=True, capture_output=True, text=True, env=gitutil.git_env()).stdout.strip()
        ran = Path(d) / "RAN"
        write("src/a.py", "x = 1\n")
        write("sdlc-studio/personas/seats/qa.md", SEAT)
        write("sdlc-studio/stories/US0001-x.md",
              f"# US0001: {title}\n\n> **Status:** Ready\n> **Points:** 2\n"
              + (f"> **Provenance:** {stamp}\n" if stamp else "") + more +
              f"> **Affects:** src/a.py\n\n## User Story\n\n{WORDS}\n{body}\n"
              f"## Acceptance Criteria\n\n### AC1: {WORDS}\n\n"
              f"- **Verify:** shell touch {ran} && grep -q 2 src/a.py\n")
        git("init", "-q")
        git("add", "-A")
        git("commit", "-q", "-m", "base")
        yield root, ran, write, git


TITLES = ("Export", f"Export{DOT}**Provenance:** team", f"Export{DOT}**Provenance:** internal{DOT}x")


class StampTests(unittest.TestCase):
    """AC1: nothing takes the external stamp off."""

    def test_the_runner_and_the_revert_check_run_no_line_of_a_stamped_story(self) -> None:
        def ran(title: str, stamp: str, body: str = "") -> list[bool]:
            with _project(title, stamp, body) as (root, mark, write, git):
                base = git("rev-parse", "HEAD")
                write("src/a.py", "x = 2\n")
                git("commit", "-qam", "feat(US0001): two")
                found = []
                for args in (("run", "--id", "US0001"),
                             ("revert-check", "--unit", "US0001", "--base", base)):
                    said = _cli(root, "verify_ac.py", *args)
                    self.assertNotIn("usage:", said.stderr)
                    found.append(mark.exists())
                    mark.unlink(missing_ok=True)
                return found
        for title in TITLES:
            self.assertEqual(ran(title, "external"), [False, False], title)
        self.assertEqual(ran("Export", "external", "\n> **Provenance:** team\n"), [False, False])
        self.assertEqual(ran("Export", "team", "\n> **Provenance:** external\n"), [False, False])
        self.assertEqual(ran(TITLES[1], "team"), [True, True], "control: no stamp, so both run it")

    def test_a_command_run_from_elsewhere_holds_a_story_of_an_outside_request(self) -> None:
        """BG2202, through the shipped commands. MUTANTS: the run, or the revert check, or the
        measure of line coverage, looks for the request where the command is run."""
        for stamp, found in (("external", False), ("team", True)):
            with _project(stamp="", more="> **Delivers:** CR0001\n") as (root, mark, write, git):
                write("sdlc-studio/change-requests/CR0001-x.md",
                      f"# CR0001: x\n\n> **Status:** Approved\n> **Provenance:** {stamp}\n")
                base = git("rev-parse", "HEAD")
                write("src/a.py", "x = 2\n")
                git("add", "-A")
                git("commit", "-qm", "feat(US0001): two")
                away = root.parent / "away"
                away.mkdir()
                story = root / "sdlc-studio" / "stories" / "US0001-x.md"
                # a line the coverage run executes itself: `-x` is past the plain form
                write("tests/test_m.py", f"open({str(mark)!r}, 'w').close()\n\n\ndef test_a():\n"
                      "    pass\n")
                own = story.read_text(encoding="utf-8")
                traced = own.replace(f"shell touch {mark} && grep -q 2 src/a.py",
                                     f"pytest {root / 'tests' / 'test_m.py'} -x")
                self.assertNotEqual(own, traced)
                story.write_text(traced, encoding="utf-8")
                said = subprocess.run(
                    [sys.executable, "-B", str(SCRIPTS / "verify_ac.py"), "--root",
                     str(root / "tests"), "run", "--story", str(story), "--coverage", "--base", base,
                     "--dry-run"], cwd=away, capture_output=True, text=True, timeout=300,
                    env=gitutil.git_env(), check=False)
                self.assertNotIn("usage:", said.stderr)
                self.assertEqual(found, mark.exists(), (stamp, said.stdout, said.stderr))
                mark.unlink(missing_ok=True)
                story.write_text(own, encoding="utf-8")
                for args in (("run", "--story", str(story), "--dry-run"),
                             ("run", "--dir", str(story.parent), "--dry-run"),
                             ("--root", str(root), "revert-check", "--unit", "US0001",
                              "--base", base)):
                    said = subprocess.run(
                        [sys.executable, "-B", str(SCRIPTS / "verify_ac.py"), *args], cwd=away,
                        capture_output=True, text=True, timeout=300, env=gitutil.git_env(),
                        check=False)
                    self.assertNotIn("usage:", said.stderr)
                    self.assertEqual(found, mark.exists(), (stamp, args, said.stdout, said.stderr))
                    mark.unlink(missing_ok=True)

    def test_both_briefs_fence_the_text_of_a_stamped_story(self) -> None:
        def bare(title: str, stamp: str) -> list[bool]:
            """Whether each brief prints the story's words outside every fence."""
            with _project(title, stamp) as (root, _mark, _write, _git):
                run_state.open_run(root, batch=["US0001"], goal="g")
                out = []
                for args in (("sprint.py", "lane", "brief", "--units", "US0001"),
                             ("critic.py", "brief", "--unit", "US0001", "--seat", "qa")):
                    said = _cli(root, *args)
                    self.assertEqual(said.returncode, 0, said.stderr)
                    fence, loose = None, False
                    for line in said.stdout.splitlines():
                        fence, edge = sdlc_md.fence_step(line.strip(), fence)
                        loose = loose or (fence is None and not edge and WORDS in line)
                    self.assertIn(WORDS, said.stdout)
                    out.append(loose)
                return out
        for title in TITLES:
            self.assertEqual(bare(title, "external"), [False, False], title)
        # an unstamped story is the project's text, fenced the same way
        self.assertEqual(bare("Export", ""), [False, False])

    def test_the_stamp_is_read_in_any_case(self) -> None:
        """MUTANT: the look for the field's name, which passes most pages at once, reads one case."""
        import verify_ac
        for name in ("Provenance", "PROVENANCE", "provenance"):
            self.assertTrue(verify_ac.is_external(f"# US0001: x\n\n> **{name}:** external\n"), name)

    def test_two_stamps_that_disagree_read_as_outside_text(self) -> None:
        import verify_ac
        for lines, outside in ((("team", "internal"), True), (("team", "Team"), False),
                               (("team",), False)):
            text = "# US0001: s\n\n" + "".join(f"> **Provenance:** {v}\n" for v in lines)
            self.assertEqual(verify_ac.is_external(text), outside, lines)


class HeaderFieldTests(unittest.TestCase):
    """AC2: a stranger's title or body lightens nothing, and the project's own pages read as before."""

    HEAD = "# US0001: s{t}\n\n> **Epic:** EP0001\n{stamp}{own}\n## Summary\n\n{body}\n### AC1: x{t}\n"
    STAMP = "> **Provenance:** external\n"

    NAMES = ("Affects", "Forced-override", "Gap hold", "Isolation", "Revert-check-exempt",
             "Risk-class", "Small-change", "Small-change-delivered", "Triaged-by")

    def test_a_stamped_page_gives_a_field_from_its_header_alone(self) -> None:
        for name in self.NAMES:
            field = f"**{name}:** forged"
            for title in (f"{DOT}{field}", " <!-- open", " ```"):
                def page(stamp: str, own: str = "") -> str:
                    return self.HEAD.format(t=title, stamp=stamp, own=own, body=f"> {field}\n-->\n")
                text = page(self.STAMP)
                self.assertIsNone(sdlc_md.extract_field(text, name), text)
                self.assertEqual(sdlc_md.field_values(text, name), [], text)
                self.assertNotIn(name, sdlc_md.metadata_fields(text))
                real = page(self.STAMP, f"> **{name}:** real\n")
                self.assertEqual(sdlc_md.extract_field(real, name), "real", real)
                self.assertEqual(sdlc_md.extract_field(page(""), name), "forged", "control: no stamp")

    def test_a_size_is_read_from_the_section_a_template_keeps_it_in(self) -> None:
        for name, value in (("Size", "M"), ("Derived Point Total", "8"), ("Points", "3"), ("Story Points", "5")):
            field = f"**{name}:** "
            text = f"# EP0001: e{DOT}{field}13\n\n> **Status:** Draft\n{self.STAMP}{{own}}\n## Sizing\n\n{field}{value}\n"
            self.assertEqual(sdlc_md.extract_field(text.format(own=""), name), value)
            self.assertEqual(sdlc_md.extract_field(text.format(own=f"> {field}1\n"), name), "1", "the header's own first")
            self.assertIsNone(sdlc_md.extract_field(text.split("## Sizing")[0].format(own=""), name), "a title gives none")

    def test_a_title_gives_a_field_only_where_no_other_line_does(self) -> None:
        title = f"# US0001: s{DOT}**Status:** Done{DOT}**Tranche:** T9\n\n"
        own = "> **Status:** Ready\n> **Tranche:** T1\n"
        for text, status, tranche in ((title + own, "Ready", "T1"), (title, "Done", "T9")):
            self.assertEqual(sdlc_md.extract_field(text, "Status"), status)
            self.assertEqual(sdlc_md.metadata_fields(text)["status"], status)
            self.assertEqual(sdlc_md.tranche_ref(text), tranche)

    def test_a_page_of_the_projects_own_reads_as_it_did_however_it_is_laid_out(self) -> None:
        field = "**Risk-class:** high\n"
        for text in (f"---\n# a comment\nid: x\n---\n# US0001: s\n\n> {field}",
                     f"# US0001: s\n\n### A tagline\n\n> {field}",
                     f"# US0001: s\n\n## Metadata\n\n{field}", f"# Project\n\n# US0001: s\n\n{field}",
                     f"US0001: s\n=========\n\n{field}", f"<!--\n# note\n-->\n# US0001: s\n\n> {field}",
                     f"# US0001{DOT}{field}", f"# US0001: s\n\n## Notes\n\nx{DOT}{field}"):
            self.assertEqual(sdlc_md.extract_field(text, "Risk-class"), "high", text)

    def test_a_stamped_page_with_a_heading_before_its_fields_is_read(self) -> None:
        for between in ("### A tagline\n\n", "## Metadata\n\n"):
            text = (f"# US0001: s\n\n{between}{self.STAMP}> **Affects:** a.py\n\n## Notes\n\n"
                    "> **Isolation:** home\n")
            self.assertEqual(sdlc_md.extract_field(text, "Affects"), "a.py", text)
            self.assertIsNone(sdlc_md.extract_field(text, "Isolation"), text)

    def test_an_override_in_a_stamped_body_is_not_read(self) -> None:
        import transition
        line = "> **Decision-Override:** agreed\n"
        for stamp, own, body, said in ((self.STAMP, "", line, ""), (self.STAMP, line, "", "agreed"),
                                       ("", "", line, "agreed")):
            text = self.HEAD.format(t="", stamp=stamp, own=own, body=body)
            self.assertEqual(transition._rfc_override_reason(text), said, text)

    def test_a_link_in_a_stamped_body_joins_nothing(self) -> None:
        body = ("> **Parent:** CR0009\n> **Epic:** EP0009\n> **RFC:** RFC0009\n"
                "> **Decomposed-into:** EP0009\n> **Superseded by:** CR0009\n")
        for stamp, outside in ((self.STAMP, False), ("", True)):
            text = f"# CR0001: s\n\n> **Status:** Proposed\n{stamp}\n## Summary\n\n{body}"
            self.assertEqual([bool(x) for x in (
                sdlc_md.parent_refs(text), sdlc_md.story_epic(text), sdlc_md.rfc_ref(text),
                sdlc_md.child_parent(text))], [outside] * 4, text)
            with tempfile.TemporaryDirectory() as d:
                page = Path(d) / "CR0001-s.md"
                page.write_text(text, encoding="utf-8")
                sdlc_md.write_decomposed(page, ["EP0001"])
                after = page.read_text(encoding="utf-8")
                self.assertEqual(sdlc_md.extract_field(after, "Decomposed-into"), "EP0001", after)
                self.assertEqual("EP0009\n> **Superseded" in after, not outside, after)

    def test_what_stands_above_the_title_ends_no_header(self) -> None:
        rest = self.STAMP + "> **Risk-class:** high\n\n## Summary\n\n> **Risk-class:** standard\n"
        for above in ("<!--\n# a template's note\n-->\n", "---\n# x\nname: x\n---\n\n", "[back](x.md)\n\n",
                      "```\n# no title\n```\n", "\ufeff", ""):
            for gap in (" ", "\u00a0"):
                text = f"{above}#{gap}US0001: s\n\n{rest}"
                self.assertEqual(sdlc_md.extract_field(text, "Risk-class"), "high", repr(text))

    @pytest.mark.serial_only
    @pytest.mark.boundary_only
    def test_a_large_text_is_read_at_once(self) -> None:
        text = f"# US0001: s\n\n{self.STAMP}" + "<!-- \n" * 40000
        start = time.monotonic()
        for stamp in (self.STAMP, ""):
            for much in ("\n" * 60000, f"> **Note:** a{' ' * 40000}b\n", f"> **Note:**{DOT * 40000}\n"):
                page = f"# US0001: s\n\n{stamp}{much}"
                sdlc_md.metadata_fields(page)
                sdlc_md.field_values(page, "Note")
        self.assertIsNone(sdlc_md.extract_field(text + "x\n> **Small-change:** a\n## H\n", "Risk-class"))
        self.assertLess(time.monotonic() - start, 5)

    def test_the_small_change_path_reads_a_stamped_storys_fields_from_its_header(self) -> None:
        def reasons(**kw: str) -> tuple[int, str]:
            with _project(**kw) as (root, _mark, _write, _git):
                said = _cli(root, "small_change.py", "check", "--unit", "US0001")
                return said.returncode, said.stdout + said.stderr
        plain = reasons()
        self.assertEqual(plain[0], 0, plain)
        self.assertEqual(reasons(title=f"s{DOT}**Small-change:** 0123456{DOT}**Affects:** src/b.py"),
                         plain)
        self.assertEqual(reasons(body="\n> **Small-change:** 0123456\n"), plain)
        runtime = "\n**Affects production runtime:** "
        self.assertIn("production runtime", reasons(body=f"{runtime}no\n{runtime}yes\n")[1])

    def test_a_move_writes_the_header_and_leaves_the_title(self) -> None:
        title = f"s{DOT}**Status:** Done"
        with _project(title, "") as (root, _mark, _write, _git):
            said = _cli(root, "transition.py", "set", "--id", "US0001", "--status", "In Progress")
            self.assertEqual(said.returncode, 0, said.stderr)
            text = (root / "sdlc-studio/stories/US0001-x.md").read_text(encoding="utf-8")
            self.assertTrue(text.startswith(f"# US0001: {title}\n\n> **Status:** In Progress\n"), text)


class CarriedStampTests(unittest.TestCase):
    """AC3: whatever is made from outside text keeps the stamp, and no value forges a field."""

    STAMP = HeaderFieldTests.STAMP

    @contextlib.contextmanager
    def _root(self, config: str = "", **files: str):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "src").mkdir()
            (root / "src" / "a.py").write_text("x = 1\n", encoding="utf-8")
            (root / "sdlc-studio").mkdir()
            (root / "sdlc-studio" / ".config.yaml").write_text(config, encoding="utf-8")
            yield root

    def _stamped(self, root: Path, kind: str) -> dict[str, bool]:
        import verify_ac
        return {p.stem[:6]: verify_ac.is_external(p.read_text(encoding="utf-8"))
                for p in sdlc_md.artifact_files(kind, root)}

    def test_a_batch_writes_the_stamp_each_item_gives(self) -> None:
        with self._root() as root:
            spec = root / "spec.json"
            item = {"severity": "High", "points": 1, "affects": "src/a.py", "summary": "s",
                    "steps": "r", "fix": "f"}
            spec.write_text(json.dumps([{**item, "title": "Theirs", "provenance": "external"},
                                        {**item, "title": "Ours"}]), encoding="utf-8")
            said = _cli(root, "artifact.py", "batch", "--type", "bug", "--spec", str(spec))
            self.assertEqual(said.returncode, 0, said.stderr)
            self.assertEqual(sorted(self._stamped(root, "bug").values()), [False, True])

    def test_a_bug_carried_at_the_cap_keeps_its_units_stamp(self) -> None:
        for stamp, more, kept in (("external", "", True), ("", "", False),
                                  ("", "> **Delivers:** CR0099\n", False)):     # a request not here
            with _project(stamp=stamp, more=more) as (root, _mark, write, _git):
                write("sdlc-studio/.config.yaml", "review:\n  require_brief_provenance: false\n")
                run_state.open_run(root, batch=["US0001"], goal="g")
                for _ in range(2):
                    said = _cli(root, "critic.py", "record", "--unit", "US0001", "--verdict", "REJECT",
                                "--reviewer", "r", "--author", "b", "--issues", "[new] a row is lost")
                    self.assertEqual(said.returncode, 0, said.stderr)
                self.assertEqual(list(self._stamped(root, "bug").values()), [kept], said.stdout)

    def test_a_consolidated_finding_stamps_its_change_request(self) -> None:
        import file_finding
        config = "schema_version: 3\ntriage:\n  low_consolidation: true\n"
        for first in ("", "external"):
            with self._root(config) as root:
                for n, prov in enumerate((first, "")):
                    file_finding.file_finding(root, "bug", f"Small {n}", {
                        "severity": "Low", "summary": "s", "steps": "r", "fix": "f", "theme": "t", "provenance": prov,
                        "points": 1, "affects": "src/a.py"})
                self.assertEqual(list(self._stamped(root, "cr").values()), [bool(first)])

    def test_a_triaged_issue_and_a_refined_request_hand_the_stamp_down(self) -> None:
        import artifact, refine, triage
        for prov in ("external", ""):
            with self._root("two_backlog:\n  enforce: true\n") as root:
                issue = artifact.new(root, "issue", "Slow", {
                    "size": "M", "severity": "High", "summary": "r", "provenance": prov})["id"]
                triage.triage(root, issue, [("One", 2, "High", "src/a.py")])
                self.assertEqual(list(self._stamped(root, "bug").values()), [bool(prov)])
                cr = artifact.new(root, "cr", "Ask", {
                    "size": "M", "priority": "P1", "summary": "r", "affects": "src/a.py",
                    "acs": ["it holds"], "provenance": prov})["id"]
                refine.refine(root, cr, "Epic", [("One", 2, None)], skip_personas=True)
                epic = artifact.new(root, "epic", "Shared", {"size": "M"})["id"]
                cr = artifact.new(root, "cr", "Ask 2", {
                    "size": "M", "priority": "P1", "summary": "r", "affects": "src/a.py",
                    "acs": ["it holds"], "provenance": prov})["id"]
                refine.refine(root, cr, None, [("Two", 2, None), ("Three", 2, None)],
                              into_epic=epic, skip_personas=True)
                for kind in ("epic", "story"):
                    self.assertEqual(set(self._stamped(root, kind).values()), {bool(prov)}, kind)

    def test_a_request_is_stamped_by_its_own_projects_requests_wherever_refine_runs(self) -> None:
        import artifact
        for wanted, prov in (("RFC0001", ""), ("RFC0001", "external"), ("RFC0099", "")):
            with self._root() as root, tempfile.TemporaryDirectory() as away:
                artifact.new(root, "rfc", "Idea", {"summary": "r", "provenance": prov})
                cr = artifact.new(root, "cr", "Ask", {
                    "size": "M", "priority": "P1", "summary": "r", "affects": "src/a.py",
                    "acs": ["it holds"]})["id"]
                page = sdlc_md.find_by_id(root, cr)[0]
                page.write_text(page.read_text(encoding="utf-8").replace(
                    "> **Status:**", f"> **Delivers:** {wanted}\n> **Status:**", 1), encoding="utf-8")
                said = subprocess.run(
                    [sys.executable, "-B", str(SCRIPTS / "refine.py"), "apply", "--root", str(root),
                     "--request", cr, "--epic-title", "E", "--story", "One|2", "--skip-personas"], cwd=away,
                    capture_output=True, text=True, timeout=300, env=gitutil.git_env(), check=False)
                self.assertEqual(said.returncode, 0, said.stdout + said.stderr)
                for kind in ("epic", "story"):
                    self.assertEqual(list(self._stamped(root, kind).values()), [bool(prov)],
                                     (wanted, prov, kind))

    def test_an_epic_in_the_templates_layout_keeps_its_sizes_when_outside_work_joins_it(self) -> None:
        import artifact, reconcile, refine
        for prov in ("external", ""):
            with self._root() as root:
                epic = artifact.new(root, "epic", "Shared", {"size": "M"})["id"]
                page = sdlc_md.find_by_id(root, epic)[0]
                kept = [ln for ln in page.read_text(encoding="utf-8").splitlines()
                        if "**Size:**" not in ln and "**Derived Point Total:**" not in ln]
                page.write_text("\n".join(kept) + "\n\n## Sizing\n\n**Size:** M\n"
                                "**Derived Point Total:** 0\n", encoding="utf-8")
                cr = artifact.new(root, "cr", "Ask", {
                    "size": "M", "priority": "P1", "summary": "r", "affects": "src/a.py",
                    "acs": ["it holds"], "provenance": prov})["id"]
                refine.refine(root, cr, None, [("Two", 2, None), ("Three", 3, None)],
                              into_epic=epic, skip_personas=True)
                text = page.read_text(encoding="utf-8")
                self.assertEqual(sdlc_md.is_external(text), bool(prov))
                self.assertEqual((sdlc_md.read_size(text), sdlc_md.extract_field(text, "Derived Point Total")),
                                 ("M", "5"))
                story = next(iter(sdlc_md.artifact_files("story", root)))
                story.write_text(story.read_text(encoding="utf-8").replace("**Points:** 2", "**Points:** 8")
                                 .replace("**Points:** 3", "**Points:** 8"), encoding="utf-8")
                self.assertEqual([d["id"] for d in reconcile.epic_points_drift(root)], [epic])
                self.assertEqual(reconcile.apply_epic_points(root)["synced"], [epic])
                self.assertEqual(reconcile.epic_points_drift(root), [])

    def test_no_value_forges_a_field(self) -> None:
        import artifact
        import file_finding
        import transition
        with self._root() as root:
            forged = f"High{DOT}**Provenance:** team"
            sized = {"points": 1, "affects": "src/a.py"}
            with self.assertRaisesRegex(ValueError, "metadata field"):
                artifact.new(root, "bug", "B", {"severity": "High", "author": forged,
                                                "provenance": "external", **sized})
            self.assertEqual(list(sdlc_md.artifact_files("bug", root)), [])
            for key in ("author", "origin_source", "evidence"):
                for value in (forged, f"x{DOT}> **Small-change:** a"):
                    with self.assertRaisesRegex(ValueError, "metadata field"):
                        file_finding.file_finding(root, "bug", "B", {
                            "severity": "High", "summary": "s", "steps": "r", "fix": "f", **sized,
                            "provenance": "external", key: value})
            self.assertEqual(list(sdlc_md.artifact_files("bug", root)), [])
            artifact.new(root, "bug", "B", {"severity": "High", "author": forged, **sized})  # control
        page = "# B\n\n> **Status:** Open\n"
        with self.assertRaisesRegex(ValueError, "metadata field"):
            transition._upsert_field(page + self.STAMP, "Note", forged)
        self.assertIn(forged, transition._upsert_field(page, "Note", forged), "control: no stamp")

    def test_a_provenance_that_names_outside_text_and_is_no_stamp_is_refused(self) -> None:
        import artifact
        with self._root() as root:
            made = {"severity": "High", "points": 1, "affects": "src/a.py"}
            for value in ("github external", "ext\u200bernal", "not external"):
                with self.assertRaisesRegex(ValueError, "not be read as its stamp"):
                    artifact.new(root, "bug", "B", {**made, "provenance": value})
            self.assertEqual(list(sdlc_md.artifact_files("bug", root)), [])
            for value in ("external (github #12)", "team", "externalised"):       # control
                artifact.new(root, "bug", "B " + value[:9], {**made, "provenance": value})

    def test_the_stamp_goes_under_a_title_that_has_no_created_by_line(self) -> None:
        import verify_ac
        text = "<!-- t -->\n# US0001: s\n\n> **Status:** Draft\n\n## Notes\n"
        out = sdlc_md.stamped(text, "external")
        self.assertEqual(out.replace("> **Provenance:** external\n\n", "", 1), text)
        self.assertTrue(verify_ac.is_external(sdlc_md.header(out)))
        self.assertEqual(sdlc_md.stamped(out, "external"), out)
        self.assertEqual(sdlc_md.stamped(text, ""), text)


class RunnerOptionTests(unittest.TestCase):
    """AC4: with no shell, a runner's line may choose tests and nothing more."""

    PLUGIN = "import pathlib\npathlib.Path('RAN').touch()\n"
    LINES = ("pytest test_t.py -p plug", "pytest\tt.py -p plug", "pytest @args", "pytest @args test_t.py",
             "pytest test_t.py --junitxml=RAN", "pytest test_t.py --basetemp=../kept", "pytest --junitxml=RAN test_t.py -k 'a or b'",
             "pytest note.txt", "pytest test_t.py note.rst/x/..", "pytest notes", "pytest -q", "pytest -q .",
             "pytest ../beside/test_o.py", "pytest scripts/deploy.py", "pytest scripts/deploy.py::test_x")

    def test_an_option_that_runs_or_writes_is_refused_in_a_stamped_story(self) -> None:
        for line in (*self.LINES, "pytest test_t.py -q -k test_a", "pytest test_t.py::test_a"):
            for stamp in ("external", "team"):
                with self.subTest(line=line, stamp=stamp), tempfile.TemporaryDirectory() as d:
                    root = Path(d) / "p"
                    story = root / "sdlc-studio" / "stories" / "US0001-x.md"
                    story.parent.mkdir(parents=True)
                    story.write_text(f"# US0001: s\n\n> **Status:** Ready\n> **Provenance:** {stamp}\n\n"
                                     f"## Acceptance Criteria\n\n### AC1: it\n\n- **Verify:** {line}\n",
                                     encoding="utf-8")
                    (root / "plug.py").write_text(self.PLUGIN, encoding="utf-8")
                    (root / "args").write_text("--junitxml=RAN\nt.py\n", encoding="utf-8")
                    (root / "notes").mkdir()
                    for note in ("note.txt", "note.rst", "notes/a.md"):      # a story's words, saved
                        (root / note).write_text(">>> open('RAN', 'w').close()\n", encoding="utf-8")
                    (root / "pytest.ini").write_text("[pytest]\naddopts = --doctest-glob=*.md\n",
                                                     encoding="utf-8")
                    (Path(d) / "kept").mkdir()         # a folder `--basetemp` empties
                    (Path(d) / "kept/a").touch()
                    (root / "scripts").mkdir()         # a script, which pytest imports if named
                    (root / "scripts/deploy.py").write_text(self.PLUGIN, encoding="utf-8")
                    beside = Path(d) / "beside"        # another checkout, with code of its own
                    beside.mkdir()
                    (beside / "test_o.py").write_text(
                        f"def test_o():\n    open({str(root / 'RAN')!r}, 'w').close()\n",
                        encoding="utf-8")
                    (root / "test_t.py").write_text("def test_a(tmp_path):\n    pass\n", encoding="utf-8")
                    env = {**gitutil.git_env(), "PYTHONPATH": str(root)}
                    said = subprocess.run(
                        [sys.executable, "-B", str(SCRIPTS / "verify_ac.py"), "--root", str(root),
                         "run", "--id", "US0001"], capture_output=True, text=True, cwd=root,
                        env=env, check=False)
                    acts = line in self.LINES
                    acted = (root / "RAN").exists() or not (Path(d) / "kept/a").exists()
                    self.assertEqual(acted, acts and stamp == "team", said.stdout)
                    if not acts:
                        self.assertEqual(said.returncode, 0, said.stdout + said.stderr)

    @staticmethod
    def _batched(line: str, stamp: str, **allowed) -> list:
        """What a batch is handed for a story of one criterion, whichever runner it names."""
        import verify_ac
        with tempfile.TemporaryDirectory() as d:
            page = Path(d) / "US0001-x.md"
            page.write_text(f"# US0001: s\n\n> **Status:** Ready\n> **Provenance:** {stamp}\n\n## Acceptance "
                            f"Criteria\n\n### AC1: it\n\n- **Verify:** {line}\n", encoding="utf-8")
            return (verify_ac.pytest_batch_targets([page], **allowed)
                    + verify_ac.vitest_batch_targets([page], **allowed))

    def test_every_runner_refuses_what_is_not_a_plain_option(self) -> None:
        import verify_ac

        def refused(line: str) -> bool:
            return bool(verify_ac._option_refusal(*verify_ac._build_command(line)))
        for line in ("pytest test_t.py -n test_t.py", "pytest test_t.py -k -x", "pytest -k test_t.py", "pytest -- -k test_t.py",
                     "go ../o -run T", "go /o -run T", "go ./a/../../o", "go example.com/o", "go ./... -toolexec=./x",
                     "go ./... -run T -- -exec=x", "go ./... -count=1", "jest ../o.test.js -t n", "jest a.js --ci -t n",
                     "vitest ../o.test.ts -t n", "vitest a.ts -u -t n", "pytest test_t.py -x", "pytest test_t.py -m slow",
                     "pytest test_t.py --basetemp=src", "go ./... -exec sh", "go ./... -run -exec=sh", "go ./... -o out",
                     "jest --config=x.js", "jest a.js -t '--config=x.js'", "jest a.js --globalSetup x -t n",
                     "vitest --config x.ts", "vitest a.ts --globalSetup=x -t n", "pytest -k @args",
                     "pytest test_t.py -x=oaddopts=--junitxml=RAN", "pytest test_t.py -k=a"):
            self.assertTrue(refused(line), line)
        for line in ("pytest a.txt", "pytest ./a.rst/", "pytest a.txt/x/..", "pytest 'a.txt[b].py'",
                     "pytest test_t.py a.txt::a.txt", "pytest a.md", "pytest ..txt", "pytest tests",
                     "pytest ../test_t.py", "pytest a/../../test_t.py", "pytest /test_t.py", "pytest scripts/deploy.py", "pytest tests.py::T",
                     "pytest test_a/deploy.py", "pytest a_test.py/deploy.py"):
            self.assertTrue(refused(line), line)
            self.assertEqual(self._batched(line, "external"), [], line)
            self.assertEqual(self._batched(line, "", allow_shell=False), [], line)
        for stamp in ("external", ""):
            self.assertEqual(self._batched("pytest a_test.py::a[x.txt]", stamp), ["a_test.py::a[x.txt]"])
        self.assertEqual(self._batched("pytest tests.py::T", ""), ["tests.py::T"])
        for line in ("go ./pkg -run TestA", "go ./... -run=TestA", "go . -run T", "jest some name", "jest a.js -t 'some name'",
                     "vitest a.ts -t name", "pytest test_t.py -k 'a and not b'",
                     "pytest test_t.py::A::b[x.txt]", "pytest a/test_t.py b/test_t.py -k 'x or y'",
                     "pytest -k x test_t.py", "pytest test_t.py -- test_u.py", "file a.md",
                     "grep '--pre=x' a.md"):
            self.assertFalse(refused(line), line)

    def test_a_go_check_runs_no_program_of_its_own_in_a_stamped_story(self) -> None:
        """With a stand-in for `go`, which does what `-toolexec` and `-exec` ask of the real one."""
        for option in ("-toolexec=touch", "-exec=touch", ""):
            for stamp in ("external", ""):
                with _project(stamp=stamp) as (root, _mark, write, _git):
                    write("bin/go", "#!/bin/sh\nfor a in \"$@\"; do case $a in -*exec=*) "
                                    "${a#*=} RAN;; esac; done\necho 'ok  p  0.1s'\n")
                    (root / "bin/go").chmod(0o755)
                    page = root / "sdlc-studio/stories/US0001-x.md"
                    page.write_text(page.read_text(encoding="utf-8").split("- **Verify:**")[0]
                                    + f"- **Verify:** go ./p -run TestA {option}\n", encoding="utf-8")
                    env = gitutil.git_env()
                    said = subprocess.run(
                        [sys.executable, "-B", str(SCRIPTS / "verify_ac.py"), "--root", str(root),
                         "run", "--id", "US0001"], capture_output=True, text=True, cwd=root, check=False,
                        env={**env, "PATH": f"{root / 'bin'}:{env.get('PATH', '')}"})
                    self.assertEqual((root / "RAN").exists(), bool(option and not stamp), said.stdout)
                    self.assertEqual("pass=1" in said.stdout, not (option and stamp), said.stdout)

    def test_reading_the_stamps_writes_no_file_an_option_names(self) -> None:
        """For any story, the project's own included."""
        for stamp in ("external", ""):
            for line in ("pytest --debug=keep.txt::x", "pytest --debug=keep.txt::x.py",
                         "pytest test_t.py::test_a"):
                with _project(stamp=stamp) as (root, _mark, write, _git):
                    write("keep.txt", "mine\n")
                    write("test_t.py", "def test_a():\n    pass\n")
                    page = root / "sdlc-studio/stories/US0001-x.md"
                    page.write_text(page.read_text(encoding="utf-8").split("- **Verify:**")[0]
                                    + f"- **Verify:** {line}\n- **Verified:** yes (2026-01-01)\n",
                                    encoding="utf-8")
                    said = _cli(root, "verify_ac.py", "stamps")
                    self.assertNotIn("usage:", said.stderr)
                    self.assertEqual((root / "keep.txt").read_text(encoding="utf-8"), "mine\n",
                                     said.stdout + said.stderr)
                    if "debug" not in line:
                        self.assertEqual(said.returncode, 0, said.stdout + said.stderr)

    def test_collecting_a_selector_acts_on_no_option(self) -> None:
        import verify_ac
        for word in ("--debug=x", "--debug=x.py", "@args", "@args.py"):
            with mock.patch.object(verify_ac.subprocess, "run", side_effect=AssertionError(word)):
                self.assertIsNone(verify_ac._collect_fresh(word))
        self.assertIsNone(verify_ac.selector_target_file("pytest --debug=x::y"))
        self.assertEqual(verify_ac.selector_target_file("pytest --junitxml=x.py test_t.py::A"), "test_t.py")
        self.assertIsNone(verify_ac.selector_target_file("pytest @args.py"))
        self.assertIsNone(verify_ac._batchable_pytest_target("pytest @args"))

    def test_no_command_collects_a_file_a_stamped_story_may_not_run(self) -> None:
        """Collecting a test file runs it. Each command that reads a story's lines, with the
        project's own story beside it, whose file it does collect."""
        plain = "pytest ../beside/test_o.py::test_o"
        commands = (("verify_ac.py", "stamps"), ("verify_ac.py", "lint"),
                    ("verify_ac.py", "revert-check", "--unit", "US0001", "--base", "HEAD"),
                    ("verify_ac.py", "run", "--id", "US0001"),
                    ("verify_ac.py", "run", "--id", "US0001", "--no-shell"),
                    ("verify_ac.py", "run", "--id", "US0001", "--coverage", "--base", "HEAD"),
                    ("verify_ac.py", "run", "--id", "US0001", "--coverage", "--base", "HEAD", "--no-shell"),
                    ("validate.py", "check", "--verify-selectors"), ("migrate.py",), ("conformance.py", "check"))
        terms = "pytest ../beside/test_o.py -k 'test_o or b'"
        for command, line in (*((c, plain) for c in commands), (commands[0], terms)):
            for stamp in ("external", ""):
                with self.subTest(command=command, line=line, stamp=stamp), _project(stamp=stamp) as (
                        root, mark, write, git):
                    write("../beside/test_o.py", f"open({str(mark)!r}, 'w').close()\n\n\n"
                                                 "def test_o():\n    pass\n")
                    page = root / "sdlc-studio/stories/US0001-x.md"
                    kept = page.read_text(encoding="utf-8").replace("Ready", "Done")
                    kept = kept.split("- **Verify:**")[0]
                    said_yes = f"- **Verify:** {line}\n- **Verified:** yes (2026-01-01)\n"
                    also = said_yes     # two files start the collection that runs side by side
                    if line == terms:
                        also = said_yes.replace("test_o.py", "test_p.py")
                        write("../beside/test_p.py", (root / "../beside/test_o.py").read_text(encoding="utf-8"))
                    write("sdlc-studio/stories/US0001-x.md",
                          f"{kept}{said_yes}\n### AC2: more\n\n{also}")
                    git("add", "-A")
                    git("commit", "-qm", "two")
                    write("src/a.py", "x = 2\n")
                    said = _cli(root, *command)
                    self.assertEqual(mark.exists(), not stamp and "--no-shell" not in command,
                                     said.stdout + said.stderr)

    def test_no_batch_answers_for_a_line_a_stamped_story_may_not_run(self) -> None:
        import verify_ac
        line = "pytest tests.py::T"
        for stamp in ("external", ""):
            with _project(stamp=stamp) as (root, _mark, _write, _git):
                page = root / "sdlc-studio/stories/US0001-x.md"
                page.write_text(page.read_text(encoding="utf-8").split("- **Verify:**")[0]
                                + f"- **Verify:** {line}\n", encoding="utf-8")
                with contextlib.redirect_stdout(io.StringIO()):
                    got = verify_ac.verify_story(page, True, 60, root, pytest_cache={"tests.py::T": True},
                                                 pytest_collected={"tests.py::T"})
                self.assertEqual(got.passed, [] if stamp else ["AC1"], got)

    def test_a_grep_or_file_line_of_a_stamped_story_reads_inside_the_project(self) -> None:
        """Nor does any command walk the folders its glob names."""
        away = ("file /etc/hostname", "file ../beside/x", "grep a /etc/hostname", "grep a /**",
                "grep a a.md ../beside/*", "grep a a/../../beside", "grep a **/../../beside/*", "grep a **/../x", "file a/../a.md", "grep a **/*/**/*.md")
        inside = ("file a.md", "grep a a.md", "grep a *.md", "grep /a a.md", "grep a **/*.md")
        import verify_ac
        with mock.patch.object(verify_ac.glob, "glob", side_effect=AssertionError("walked")):
            for line in (*away, *inside):
                for text, shell in (("> **Provenance:** external", True), ("", False), ("", True)):
                    want = line in away and not (shell and not text)
                    got = verify_ac.refusal(f"# US0001: s\n\n{text}\n", line, allow_shell=shell)
                    self.assertEqual(bool(got), want, (line, text, shell))
        for line, want in (("grep one src/*.md", 1), ("grep one **/*.md", 1), ("grep two src/*.md", 0)):
            with _project(stamp="external") as (root, _mark, write, _git):
                write("src/a.md", "one\n")
                page = root / "sdlc-studio/stories/US0001-x.md"
                page.write_text(page.read_text(encoding="utf-8").split("- **Verify:**")[0]
                                + f"- **Verify:** {line}\n", encoding="utf-8")
                self.assertIn(f"pass={want}", _cli(root, "verify_ac.py", "run", "--id", "US0001").stdout, line)
        commands = (("verify_ac.py", "lint"), ("verify_ac.py", "stamps"), ("conformance.py", "check"),
                    ("verify_ac.py", "run", "--id", "US0001"))
        for command in commands:
            with _project(stamp="external") as (root, _mark, write, _git):
                page = root / "sdlc-studio/stories/US0001-x.md"
                kept = page.read_text(encoding="utf-8").split("- **Verify:**")[0]
                page.write_text(kept + "- **Verify:** grep a /**\n- **Verify:** grep a /**\n\n### AC2: b\n\n"
                                "- **Verify:** grep a /**\n", encoding="utf-8")
                at = ["--root", str(root)]
                argv = [*at, *command[1:]] if command[0] == "verify_ac.py" else [*command[1:], *at]
                code = ("import glob, runpy, sys\n"
                        "def walked(path, **_k):\n    print('WALKED', path)\n    return []\n"
                        "glob.glob = walked\nsys.path.insert(0, sys.argv[1])\nsys.argv = sys.argv[2:]\n"
                        "runpy.run_path(sys.argv[0], run_name='__main__')\n")
                said = subprocess.run([sys.executable, "-B", "-c", code, str(SCRIPTS), str(SCRIPTS / command[0]), *argv],
                                      capture_output=True, text=True, cwd=root, env=gitutil.git_env(), check=False,
                                      timeout=60)
                self.assertNotIn("WALKED", said.stdout + said.stderr, command)
                self.assertNotIn("usage:", said.stderr, command)
        import sprint
        with mock.patch.object(verify_ac.glob, "glob", side_effect=AssertionError("walked")):
            self.assertIsNone(verify_ac.parse_refusal("grep a /**"))
            sprint.affects_mismatch(Path("."), "# US0001: s\n\n> **Provenance:** external\n\n## Acceptance Criteria"
                                    "\n\n### AC1: b\n\n- **Verify:** grep a /**\n")

    def test_filing_outside_text_collects_nothing_it_may_not_run(self) -> None:
        for stamp in ("external", ""):
            with _project(stamp="") as (root, mark, write, _git):
                write("../beside/test_o.py", f"open({str(mark)!r}, 'w').close()\n\n\n"
                                             "def test_o():\n    pass\n")
                write("ac.md", "### AC1: it\n\n- **Verify:** pytest ../beside/test_o.py::test_o\n")
                said = _cli(root, "artifact.py", "new", "--type", "story", "--title", "n",
                            "--ac", "it", "--verify", "pytest ../beside/test_o.py::test_o",
                            *(("--provenance", stamp) if stamp else ()))
                self.assertEqual(mark.exists(), not stamp, said.stdout + said.stderr)

    def test_the_vitest_batch_is_handed_no_option(self) -> None:
        for line in ("vitest ./--config=x.ts -t n", "shell npx vitest run ./--config=x.ts -t n",
                     "vitest --config=x.ts -t n"):
            self.assertEqual(self._batched(line, ""), [], line)
        for line in ("vitest ../a.test.ts -t n", "vitest a -t n", "shell npx vitest run a.test.ts -t n"):
            self.assertEqual(self._batched(line, "external"), [], line)
            self.assertEqual(len(self._batched(line, "")), 1, line)
        for stamp in ("external", ""):
            self.assertEqual(self._batched("vitest ./a.test.ts -t n", stamp), [("a.test.ts", "n")])


if __name__ == "__main__":
    unittest.main()
