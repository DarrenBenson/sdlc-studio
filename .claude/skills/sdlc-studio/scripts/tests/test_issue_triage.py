"""Unit tests for the discovery track: the Issue type and the triage ceremony (RFC0039, EP0038).

The Issue is the defect-side DISCOVERY item: a raw report triaged into the bugs that deliver its
fix, the mirror of a request refined into stories. These tests pin:

- the vocabulary (`is_discovery` includes the Issue; `is_request` does not) - US0137;
- the artefact type (create + validate + prefix + sizing) - US0138;
- the triage command (apply/show, atomicity, the refusals) - US0139;
- the gates (G1 plan-refuse, the undecomposed check, G2 terminal-derivation) - US0140;
- refine show accepting an already-decomposed request (CR0275) - US0142.

Run from the repo root:
    python3 -m unittest discover -s .claude/skills/sdlc-studio/scripts/tests
"""
from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

_SCRIPTS = Path(__file__).resolve().parent.parent


def _load(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, _SCRIPTS / filename)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


sys.path.insert(0, str(_SCRIPTS))
sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/, for the gitutil helper
from lib import sdlc_md  # noqa: E402
artifact = _load("artifact", "artifact.py")
reconcile = _load("reconcile", "reconcile.py")
transition = _load("transition", "transition.py")
status = _load("status", "status.py")
sprint = _load("sprint", "sprint.py")
refine = _load("refine", "refine.py")
triage = _load("triage", "triage.py")
validate = _load("validate", "validate.py")


def _enforce(root: Path, *, v3: bool = False, low_consolidation: bool = False) -> None:
    p = root / "sdlc-studio" / ".config.yaml"
    p.parent.mkdir(parents=True, exist_ok=True)
    head = "schema_version: 3\n" if v3 else ""
    if low_consolidation:
        head += "triage:\n  low_consolidation: true\n"
    p.write_text(head + "two_backlog:\n  enforce: true\n", encoding="utf-8")


def _new_issue(root: Path, title: str = "Checkout 500s", severity: str = "High",
               size: str = "M") -> str:
    """Create an Issue via the deterministic creator; return its id."""
    res = artifact.new(root, "issue", title,
                       {"size": size, "severity": severity, "summary": "A raw report."})
    return res["id"]


def _touch_affects(root: Path, *rel: str) -> None:
    """Create the files a triaged bug's Affects must resolve to (the grooming gate checks they
    exist on disk)."""
    for r in rel:
        p = root / r
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("", encoding="utf-8")


# --- US0137: the discovery vocabulary --------------------------------------------------------

class DiscoveryVocabTests(unittest.TestCase):
    def test_is_discovery_includes_issue_is_request_does_not(self) -> None:
        # An Issue is a Discovery item but NOT a request: refined vs triaged must not conflate.
        self.assertTrue(sdlc_md.is_discovery("issue"))
        self.assertTrue(sdlc_md.is_discovery("cr"))
        self.assertTrue(sdlc_md.is_discovery("rfc"))
        self.assertFalse(sdlc_md.is_request("issue"))
        self.assertTrue(sdlc_md.is_request("cr"))

    def test_delivery_types_are_not_discovery(self) -> None:
        for t in ("story", "bug", "epic"):
            self.assertFalse(sdlc_md.is_discovery(t), t)

    def test_issue_status_vocab_and_terminals(self) -> None:
        self.assertEqual(sdlc_md.create_status("issue"), "Open")
        # Resolved is the DERIVED successful terminal (first absorbing in vocab order).
        self.assertEqual(sdlc_md.default_terminal_status("issue"), "Resolved")
        self.assertIn("Resolved", sdlc_md.terminal_statuses("issue"))
        self.assertIn("Won't Fix", sdlc_md.terminal_statuses("issue"))
        self.assertFalse(sdlc_md.is_terminal_status("issue", "Triaging"))
        self.assertFalse(sdlc_md.is_terminal_status("issue", "Triaged"))


# --- US0138: the Issue artefact type ---------------------------------------------------------

class IssueArtefactTests(unittest.TestCase):
    def test_create_writes_size_severity_and_report(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            iid = _new_issue(root, size="M", severity="High")
            self.assertEqual(iid, "IS0001")
            text = (root / "sdlc-studio" / "issues" / "IS0001-checkout-500s.md").read_text()
            self.assertEqual(sdlc_md.extract_field(text, "Status"), "Open")
            self.assertEqual(sdlc_md.read_size(text), "M")
            self.assertEqual(sdlc_md.extract_field(text, "Severity"), "High")
            # An Issue is NOT a delivery unit: no Points.
            self.assertIsNone(sdlc_md.read_points(text))
            self.assertIn("## Report", text)

    def test_id_prefix_parses(self) -> None:
        self.assertEqual(sdlc_md.extract_record_id("IS0007-a-thing"), "IS0007")
        self.assertEqual(sdlc_md.ARTIFACT_TYPES["issue"], ("sdlc-studio/issues", "IS"))

    def test_created_issue_validates_clean(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _new_issue(root)
            path = root / "sdlc-studio" / "issues" / "IS0001-checkout-500s.md"
            errs = [f for f in validate.validate_file(path, "issue", root)
                    if f.get("level") == "error"]
            self.assertEqual(errs, [], errs)

    def test_created_issue_leaves_reconcile_clean(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _new_issue(root)
            # per-type census (index rows vs files vs summary) is clean for the new issue index
            self.assertEqual(reconcile.detect_type("issue", root)["drift"], [])


# --- US0139: the triage command --------------------------------------------------------------

class TriageTests(unittest.TestCase):
    def test_triage_mints_bugs_and_wires_both_sides(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _enforce(root)
            _touch_affects(root, "src/a.py", "src/b.py")
            iid = _new_issue(root)
            res = triage.triage(root, iid,
                                [("Null total throws", 3, "High", "src/a.py"),
                                 ("Retry storm", 5, "Medium", "src/b.py")])
            self.assertEqual(res["bugs"], ["BG0001", "BG0002"])
            self.assertEqual(res["points"], 8)
            self.assertEqual(res["status"], "Triaged")
            issue = (root / "sdlc-studio" / "issues" / "IS0001-checkout-500s.md").read_text()
            self.assertEqual(sdlc_md.decomposed_ids(issue), ["BG0001", "BG0002"])
            self.assertEqual(sdlc_md.extract_field(issue, "Status"), "Triaged")
            for bid in ("BG0001", "BG0002"):
                bpath, _ = sdlc_md.find_by_id(root, bid)
                self.assertEqual(sdlc_md.child_parent(bpath.read_text()), iid)
            self.assertEqual(reconcile.undecomposed_drift(root), [])

    def test_triage_refuses_a_non_issue(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _enforce(root)
            _touch_affects(root, "src/a.py")
            # a CR is refined, not triaged
            artifact.new(root, "cr", "A change", {"size": "M", "priority": "P2", "affects": "src/a.py",
                         "ctype": "Feature", "summary": "s", "impact": "i", "acs": ["a"]})
            with self.assertRaises(ValueError):
                triage.triage(root, "CR0001", [("x", 2, "Low", "src/a.py")])

    def test_triage_refuses_an_already_triaged_issue(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _enforce(root)
            _touch_affects(root, "src/a.py")
            iid = _new_issue(root)
            triage.triage(root, iid, [("b1", 2, "Low", "src/a.py")])
            with self.assertRaises(ValueError):
                triage.triage(root, iid, [("b2", 2, "Low", "src/a.py")])

    def test_triage_refuses_empty_breakdown(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _enforce(root)
            iid = _new_issue(root)
            with self.assertRaises(ValueError):
                triage.triage(root, iid, [])

    def test_triage_is_atomic_a_bad_bug_mints_nothing(self) -> None:
        # The 2nd bug's Affects does not resolve: grooming fails at pre-flight, so NEITHER bug is
        # minted and the Issue is untouched (no orphan file, no orphan index row, still Open).
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _enforce(root)
            _touch_affects(root, "src/a.py")   # only the first exists
            iid = _new_issue(root)
            with self.assertRaises(ValueError):
                triage.triage(root, iid,
                              [("good", 2, "Low", "src/a.py"),
                               # BG0558: a TYPO of src/a.py, not a path matching no basename.
                               ("bad", 3, "Low", "elsewhere/a.py")])
            issue = (root / "sdlc-studio" / "issues" / "IS0001-checkout-500s.md").read_text()
            self.assertEqual(sdlc_md.extract_field(issue, "Status"), "Open")
            self.assertEqual(sdlc_md.decomposed_ids(issue), [])
            self.assertEqual(list((root / "sdlc-studio" / "bugs").glob("BG*.md")), [])

    def test_triage_off_scale_points_mints_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _enforce(root)
            _touch_affects(root, "src/a.py")
            _new_issue(root)
            with self.assertRaises(ValueError):
                triage.parse_bug_spec("a title|4|Low|src/a.py")   # 4 is off the Fibonacci scale

    def test_triage_dry_run_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _enforce(root)
            _touch_affects(root, "src/a.py")
            iid = _new_issue(root)
            res = triage.triage(root, iid, [("b", 2, "Low", "src/a.py")], dry_run=True)
            self.assertTrue(res["dry_run"])
            issue = (root / "sdlc-studio" / "issues" / "IS0001-checkout-500s.md").read_text()
            self.assertEqual(sdlc_md.decomposed_ids(issue), [])
            self.assertEqual(list((root / "sdlc-studio" / "bugs").glob("BG*.md")), [])

    def test_parse_bug_spec_defaults_severity(self) -> None:
        self.assertEqual(triage.parse_bug_spec("a title|3"), ("a title", 3, "Medium", None))
        self.assertEqual(triage.parse_bug_spec("t|5|High|src/x.py"), ("t", 5, "High", "src/x.py"))

    def test_same_title_bugs_coexist(self) -> None:
        # two bugs with the SAME title get distinct ids (part of the filename), so no slug
        # collision - both mint, no rollback, no orphan.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _enforce(root)
            _touch_affects(root, "src/a.py")
            iid = _new_issue(root)
            res = triage.triage(root, iid,
                                [("Same title", 2, "Low", "src/a.py"),
                                 ("Same title", 3, "Low", "src/a.py")])
            self.assertEqual(len(res["bugs"]), 2)
            self.assertEqual(len(set(res["bugs"])), 2)          # distinct ids
            self.assertEqual(reconcile.detect_type("bug", root)["drift"], [])

    def test_v3_low_severity_triage_mints_individual_bugs_not_a_cr(self) -> None:
        # Regression guard: on a schema-v3 project that opts into `triage.low_consolidation`, a
        # Low-severity bug is folded into a consolidation CR by the finding-noise controls. A
        # TRIAGED bug is a deliberate decomposition unit and must bypass that (consolidate=False),
        # or the Issue would be wired to a CR instead of a bug and the preflight (which cannot see
        # the divergence) would pass. The opt-in is explicit: off (the default) passes vacuously.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _enforce(root, v3=True, low_consolidation=True)
            _touch_affects(root, "src/a.py", "src/b.py")
            iid = _new_issue(root)
            res = triage.triage(root, iid,
                                [("A low bug", 2, "Low", "src/a.py"),
                                 ("A high bug", 3, "High", "src/b.py")])
            self.assertEqual(len(res["bugs"]), 2)
            # every child is a BUG, never a consolidation CR
            for bid in res["bugs"]:
                self.assertTrue(sdlc_md.norm_id(bid).startswith("BG"), bid)
            self.assertEqual(list((root / "sdlc-studio" / "change-requests").glob("CR*.md")), [])
            issue_path, _ = sdlc_md.find_by_id(root, iid)
            children = sdlc_md.children_of(root, iid)
            self.assertTrue(all(t == "bug" for _, t in children), children)
            self.assertEqual(reconcile.detect_type("bug", root)["drift"], [])


# --- US0140: the gates -----------------------------------------------------------------------

class IssueGateTests(unittest.TestCase):
    def test_plan_refuses_an_issue_when_enforced(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _enforce(root)
            _new_issue(root)
            wl = root / "wl.txt"
            wl.write_text("IS0001\n", encoding="utf-8")
            rc = sprint.main(["plan", "--worklist", str(wl), "--root", str(root), "--no-fetch"])
            self.assertEqual(rc, 2)

    def test_open_issue_not_flagged_triaging_childless_is(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _enforce(root)
            iid = _new_issue(root)
            # Open is intake - not flagged.
            self.assertEqual(reconcile.undecomposed_drift(root), [])
            # Accepted (Triaging) but childless - flagged as needs-triage.
            transition.transition(root, iid, "Triaging")
            drift = reconcile.undecomposed_drift(root)
            self.assertEqual([x["id"] for x in drift], [iid])
            self.assertIn("triage it into the bugs", drift[0]["fix"])

    def test_issue_resolved_is_derived_from_children(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _enforce(root)
            _touch_affects(root, "src/a.py", "src/b.py")
            iid = _new_issue(root)
            triage.triage(root, iid, [("b1", 2, "Low", "src/a.py"), ("b2", 3, "Low", "src/b.py")])
            # bugs still Open -> Resolved is blocked (G2)
            with self.assertRaises(ValueError):
                transition.transition(root, iid, "Resolved")
            # resolve both bugs (force past the unrelated verification-depth gate), then it passes
            transition.transition(root, "BG0001", "Fixed", force=True)
            transition.transition(root, "BG0002", "Won't Fix", force=True)
            transition.transition(root, iid, "Resolved")
            issue = (root / "sdlc-studio" / "issues" / "IS0001-checkout-500s.md").read_text()
            self.assertEqual(sdlc_md.extract_field(issue, "Status"), "Resolved")

    def test_childless_issue_cannot_be_resolved_by_assertion(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _enforce(root)
            iid = _new_issue(root)
            with self.assertRaises(ValueError):
                transition.transition(root, iid, "Resolved")
            # but it CAN be closed as Won't Fix without children (asserts no delivery)
            transition.transition(root, iid, "Won't Fix")

    def test_status_backlog_buckets_issue_under_discovery(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _enforce(root)
            _new_issue(root)
            data = status.backlog(root, ("issue", "bug", "cr", "rfc", "story", "epic"))
            summary = status._two_backlog_summary(data)
            self.assertIn("issue", summary["discovery"]["types"])
            self.assertNotIn("issue", summary["delivery"]["types"])


# --- US0142 (CR0275): refine show on an already-decomposed request ----------------------------

class RefineShowDecomposedTests(unittest.TestCase):
    def _decomposed_cr(self, root: Path) -> str:
        _enforce(root)
        _touch_affects(root, "src/a.py")
        artifact.new(root, "cr", "A change", {"size": "M", "priority": "P2", "affects": "src/a.py",
                     "ctype": "Feature", "summary": "s", "impact": "i", "acs": ["a"]})
        refine.refine(root, "CR0001", "The epic", [("A story", 2, "src/a.py")])
        return "CR0001"

    def test_show_accepts_a_decomposed_request_and_lists_epics(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            cid = self._decomposed_cr(root)
            info = refine.refinable(root, cid, allow_decomposed=True)
            self.assertTrue(info["decomposed_into"])       # lists its existing epic(s)
            self.assertTrue(info["decomposed_into"][0].startswith("EP"))

    def test_apply_still_refuses_a_decomposed_request(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            cid = self._decomposed_cr(root)
            with self.assertRaises(ValueError):
                refine.refinable(root, cid)   # default allow_decomposed=False
            with self.assertRaises(ValueError):
                refine.refine(root, cid, "x", [("y", 2, None)])

    def test_show_still_refuses_a_non_request(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _new_issue(root)
            with self.assertRaises(ValueError):
                refine.refinable(root, "IS0001", allow_decomposed=True)


class TriageBugBodyTests(unittest.TestCase):
    """A bug triage mints, or previews on a dry run, carries a summary, steps and a fix that
    validate reads as content: its body holds no template placeholder validate reports."""

    BUGS = [("Null total throws", 3, "High", "src/a.py"), ("Retry storm", 5, "Medium", "src/b.py")]

    def _assert_clean(self, root: Path, path: Path) -> None:
        body = path.read_text(encoding="utf-8")
        self.assertNotIn("{{", body)
        said = [f for f in validate.validate_file(path, "bug", root)
                if f.get("rule") == "placeholder" or "{{" in str(f)]
        self.assertEqual(said, [], said)
        # each scaffold line points back at the Issue it was triaged from
        for heading in ("Summary", "Steps to Reproduce", "Proposed Fix"):
            section = body.split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]
            self.assertRegex(section, r"\bIS\d{4}\b", heading)

    def test_a_decomposed_bug_carries_no_steps_or_fix_placeholder(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _enforce(root)
            _touch_affects(root, "src/a.py", "src/b.py")
            iid = _new_issue(root)
            res = triage.triage(root, iid, self.BUGS)
            self.assertEqual(len(res["bugs"]), 2)
            for bid in res["bugs"]:
                bpath, _ = sdlc_md.find_by_id(root, bid)
                self._assert_clean(root, bpath)

        # The dry run previews each bug through a dry-run mint: mint what it previewed for real,
        # in a fresh project, and the body it would have written is as clean.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _enforce(root)
            _touch_affects(root, "src/a.py", "src/b.py")
            iid = _new_issue(root)
            with mock.patch.object(triage.artifact, "new", wraps=triage.artifact.new) as spy:
                res = triage.triage(root, iid, self.BUGS, dry_run=True)
            self.assertTrue(res["dry_run"])
            previews = [c for c in spy.call_args_list if c.kwargs.get("dry_run")]
            self.assertEqual(len(previews), len(self.BUGS))
            for call in previews:
                _, type_, title, fields = call.args
                with tempfile.TemporaryDirectory() as d2:
                    fresh = Path(d2)
                    _enforce(fresh)
                    _touch_affects(fresh, "src/a.py", "src/b.py")
                    made = artifact.new(fresh, type_, title, dict(fields), consolidate=False)
                    self._assert_clean(fresh, Path(made["path"]))


class LC061RecordedPathTests(unittest.TestCase):
    """LC-061 graduates (US1448) on its two recorded hits staying fixed: each test replays one
    hit's own reproduction and names the bug whose fix it pins."""

    def test_bg1969_a_one_bug_triage_validates_with_no_placeholder(self) -> None:
        # BG1969's round-two hit: triage an Issue into one bug, then validate the minted bug;
        # the finding was `unresolved placeholder in body: {{symptom}}`, the summary slot
        # `_bug_fields` left to the template.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _enforce(root)
            _touch_affects(root, "src/a.py")
            iid = _new_issue(root)
            res = triage.triage(root, iid, [("Null total throws", 3, "High", "src/a.py")])
            self.assertEqual(len(res["bugs"]), 1)
            bpath, _ = sdlc_md.find_by_id(root, res["bugs"][0])
            self.assertNotIn("{{", bpath.read_text(encoding="utf-8"))
            said = [f for f in validate.validate_file(bpath, "bug", root)
                    if f.get("rule") == "placeholder"]
            self.assertEqual(said, [], said)

    def _excused(self, block: str) -> bool:
        """`gate._close_owned_change_only` over a repo whose story gained `block` with its
        close-owned key moved from `no` to `yes`, as the review-currency carve-out reads it."""
        import gate  # noqa: PLC0415 - the carve-out's owner, read only by this pin
        import gitutil  # noqa: PLC0415 - confined git for the fixture repo
        head = "# US0003: z\n\n> **Status:** Review\n\nbody\n"
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            story = root / "sdlc-studio" / "stories" / "US0003-z.md"
            story.parent.mkdir(parents=True)
            gitutil.git(["init", "-q"], cwd=root)
            gitutil.git(["config", "user.email", "t@example.com"], cwd=root)
            gitutil.git(["config", "user.name", "t"], cwd=root)
            story.write_text(head + block.format("no"), encoding="utf-8")
            gitutil.git(["add", "-A"], cwd=root)
            gitutil.git(["commit", "-q", "-m", "seed"], cwd=root)
            base = gitutil.git(["rev-parse", "HEAD"], cwd=root).stdout.strip()
            story.write_text(head + block.format("yes"), encoding="utf-8")
            return gate._close_owned_change_only(root, story, base)

    def test_bg1970_the_carve_out_excuses_no_key_commonmark_reads_as_code(self) -> None:
        # BG1970's two recorded shapes: a key indented past a list item whose first line is a
        # heading, and a key after a fence line outside the quote the fence opened in.
        for block in ("- # h\n      Verified: {}\n", "> ```\n> a\n```\nVerified: {}\n"):
            with self.subTest(block):
                self.assertFalse(self._excused(block), repr(block))
        # Controls: the same key as prose is excused, so the pin is not a carve-out shut tight.
        # Without markdown-it-py (BG2082) a fence inside a quote is a shape the stdlib reader
        # cannot place, so it refuses every key after one; the plain control still holds.
        self.assertTrue(self._excused("- h\n  Verified: {}\n"))
        block = "> ```\n> a\n> ```\nVerified: {}\n"
        with self.subTest(control=block):
            self.assertEqual(importlib.util.find_spec("markdown_it") is not None,
                             self._excused(block), repr(block))


if __name__ == "__main__":
    unittest.main()
