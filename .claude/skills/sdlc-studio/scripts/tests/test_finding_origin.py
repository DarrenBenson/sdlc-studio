"""Every filed finding records its origin, and the run report counts them by origin.

A bug records where its defect came from: a `regression` a unit introduced into working code, a
`gap` a unit left uncovered, or a `pre-existing` defect already true of the tree, with its source
(the unit, or a rough date). The filing command refuses an origin outside the three or one with
no source; a bug with no origin is never refused (D0726) but derived, from a critic tag in its
title or summary, else pre-existing, marked derived and warned of once it is written; a writer
with no filer to ask derives it too (the review carry from its finding tags, triage as
pre-existing on the Issue's date, the library filers as pre-existing marked derived);
`validate.py check` reports an open bug under the reach rule whose Origin is missing or unknown;
and the operator summary counts the run's filed bugs by origin.

Every writer is driven through its shipped entry point in a throwaway project.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/file_finding.py
from __future__ import annotations

import contextlib
import io
import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))
import artifact  # noqa: E402
import command_audit  # noqa: E402
import critic  # noqa: E402
import file_finding  # noqa: E402
import gate  # noqa: E402
import lessons  # noqa: E402
import sprint_report  # noqa: E402
import triage  # noqa: E402
import validate  # noqa: E402
from lib import run_state, sdlc_md  # noqa: E402

REACH = ["src/collide.py", "src/floor.py"]
BUG_FLAGS = ["--severity", "Medium", "--summary", "A body falls through the floor tile.",
             "--steps", "1. Drop a crate on the seam.", "--fix", "Close the seam gap.",
             "--affects", "src/collide.py, src/floor.py", "--points", "3",
             "--reach", REACH[0], "--reach", REACH[1],
             "--invariant", "No moving body passes through solid geometry on any path"]


def _project(d: str) -> Path:
    root = Path(d)
    (root / "sdlc-studio").mkdir(parents=True)
    (root / "sdlc-studio" / ".config.yaml").write_text(
        "review:\n  require_brief_provenance: false\n", encoding="utf-8")
    for rel in (*REACH, "tests/test_collide.py",
                ".claude/skills/sdlc-studio/reference-scripts.md"):
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text("x = 1\n", encoding="utf-8")
    stories = root / "sdlc-studio" / "stories"
    stories.mkdir()
    (stories / "US0001-a-unit.md").write_text(
        "# US0001: a unit\n\n> **Status:** Review\n> **Epic:** EP0001\n> **Points:** 3\n"
        "> **Affects:** src/collide.py\n\n## Acceptance Criteria\n\n"
        "- [ ] **AC1** the parser keeps every row\n  - **Verify:** shell true\n",
        encoding="utf-8")
    return root


def _run(module, argv: list[str]) -> tuple[int, str]:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            rc = module.main(argv)
        except SystemExit as exc:
            rc = exc.code
    return rc, buf.getvalue()


def _bugs(root: Path) -> list[Path]:
    return sorted((root / "sdlc-studio" / "bugs").glob("BG*.md"))


def _origin(path: Path) -> str | None:
    return sdlc_md.extract_field(path.read_text(encoding="utf-8"), "Origin")


class _Base(unittest.TestCase):
    def setUp(self) -> None:
        env = mock.patch.dict(os.environ, {
            run_state.TRANSCRIPTS_ENV: "/nonexistent-transcripts-for-tests",
            "SDLC_TRIAGE_SESSION": "finding-origin-session"})
        env.start()
        self.addCleanup(env.stop)

    def new_bugs(self, root: Path, before: set[Path], n: int, out: str) -> list[Path]:
        made = [b for b in _bugs(root) if b not in before]
        self.assertEqual(n, len(made), out)
        return made


class FilingOriginTests(_Base):
    def test_a_bug_records_its_origin_and_an_unknown_one_is_refused(self) -> None:
        """AC1. Filed by flags and by fields file, the bug carries `Origin: <value> (<source>)`;
        a filing with an origin outside the three or with no source is refused before any id is
        reserved, naming the allowed values, and one with no origin is filed with a derived
        origin marked as such and a warning after it is written. MUTANT: accept an unknown
        origin; MUTANT: drop the warning; MUTANT: drop the Origin line from the bug renderer."""
        with tempfile.TemporaryDirectory() as d:
            root = _project(d)
            r = str(root)
            base = ["file", "--type", "bug", *BUG_FLAGS, "--root", r]
            for n, (value, source) in enumerate((("regression", "US0001"), ("gap", "US0001"),
                                                 ("pre-existing", "2026-11"))):
                before = set(_bugs(root))
                rc, out = _run(file_finding, [*base, "--title", f"flag filing {n} {value}",
                                              "--origin", value, "--origin-source", source])
                self.assertEqual(0, rc, out)
                made = self.new_bugs(root, before, 1, out)
                self.assertEqual(f"{value} ({source})", _origin(made[0]))
                self.assertIn(f"> **Origin:** {value} ({source})\n",
                              made[0].read_text(encoding="utf-8"))
                self.assertEqual([], validate.bug_origin_gaps(made[0].read_text("utf-8")))
            doc = {"type": "bug", "title": "document filing", "severity": "High",
                   "summary": "A body falls through the wall tile.", "steps": "1. Push.",
                   "fix": "Close it.", "affects": "src/floor.py", "points": 2,
                   "reach": REACH, "invariant": "No body passes a wall on any path",
                   "origin": "Regression", "origin_source": "US0001"}
            (root / "f.json").write_text(json.dumps(doc), encoding="utf-8")
            before = set(_bugs(root))
            rc, out = _run(file_finding, ["file", "--fields-file", str(root / "f.json"),
                                          "--root", r])
            self.assertEqual(0, rc, out)
            self.assertEqual("regression (US0001)",
                             _origin(self.new_bugs(root, before, 1, out)[0]))
            # No origin: derived, marked derived, and warned once the bug is written.
            for argv, how in (([*base, "--title", "flag filing with no origin"], "flags"),
                              (None, "fields file")):
                if argv is None:
                    (root / "f.json").write_text(json.dumps(
                        {k: v for k, v in doc.items() if k not in ("origin", "origin_source")}
                        | {"title": "document filing with no origin"}), encoding="utf-8")
                    argv = ["file", "--fields-file", str(root / "f.json"), "--root", r]
                before = set(_bugs(root))
                rc, out = _run(file_finding, argv)
                self.assertEqual(0, rc, f"{how}: {out}")
                made = self.new_bugs(root, before, 1, out)
                self.assertRegex(_origin(made[0]) or "", r"^pre-existing \(\d{4}-\d{2}-\d{2}, "
                                 + re.escape(validate.DERIVED_ORIGIN_MARK) + r"\)$", how)
                self.assertRegex(out, r"warning: bug named no origin.*confirm it", how)
                self.assertEqual([], validate.bug_origin_gaps(made[0].read_text("utf-8")))
            # Refusals: nothing filed, no id reserved, and the allowed values named.
            last = max(_bugs(root)).name[:6]
            for extra, why in ((["--origin", "blame", "--origin-source", "US0001"], "unknown"),
                               (["--origin", "new", "--origin-source", "US0001"], "a tag"),
                               (["--origin", "gap"], "no source")):
                with self.subTest(why=why):
                    before = set(_bugs(root))
                    rc, out = _run(file_finding, [*base, "--title", f"refused {why}", *extra])
                    self.assertEqual(1, rc, out)
                    self.assertIn("file refused", out)
                    self.assertIn("--origin regression|gap|pre-existing", out)
                    self.assertEqual(before, set(_bugs(root)), why)
            for value, source in (("unknown", "US0001"), ("gap", "")):
                bad = {**doc, "origin": value, "origin_source": source,
                       "title": f"document refused {value}"}
                (root / "f.json").write_text(json.dumps(bad), encoding="utf-8")
                before = set(_bugs(root))
                rc, out = _run(file_finding, ["file", "--fields-file", str(root / "f.json"),
                                              "--root", r])
                self.assertEqual(1, rc, out)
                self.assertIn("regression|gap|pre-existing", out)
                self.assertEqual(before, set(_bugs(root)))
            # No refusal reserved an id: the next filing takes the number after the last one.
            before = set(_bugs(root))
            rc, out = _run(file_finding, [*base, "--title", "filed after the refusals",
                                          "--origin", "gap", "--origin-source", "US0001"])
            self.assertEqual(0, rc, out)
            self.assertEqual(f"BG{int(last[2:]) + 1:04d}",
                             self.new_bugs(root, before, 1, out)[0].name[:6])


class EveryWriterOriginTests(_Base):
    def test_every_bug_writer_records_a_valid_origin_and_validate_checks_it(self) -> None:
        """AC2. Every writer of a bug, through its shipped entry point, writes an Origin from the
        three: the filer-driven ones as supplied (artifact `new` deriving one, with a warning,
        when omitted), triage as pre-existing on the Issue's date, the review carry from its
        finding tags, and the library filers as pre-existing marked derived. `validate.py check`
        reports an open bug under the reach rule with no Origin or an unknown one, and not a
        legacy one. MUTANT: skip `resolve_origin` in the funnel; MUTANT: map `[regression]` to
        gap; MUTANT: drop the Origin check from validate."""
        origins = set(validate.BUG_ORIGINS)
        self.assertEqual({"regression", "gap", "pre-existing"}, origins)
        with tempfile.TemporaryDirectory() as d:
            root = _project(d)
            r = str(root)
            # 1-2. `file_finding.py file`, as supplied (AC1 pins the fields file).
            before = set(_bugs(root))
            rc, out = _run(file_finding, ["file", "--type", "bug", "--title", "quokka ladder",
                                          *BUG_FLAGS, "--origin", "gap", "--origin-source",
                                          "US0001", "--root", r])
            self.assertEqual(0, rc, out)
            self.assertEqual("gap (US0001)", _origin(self.new_bugs(root, before, 1, out)[0]))
            # 3. `artifact.py new`: as supplied, and derived with a warning when omitted.
            before = set(_bugs(root))
            rc, out = _run(artifact, ["new", "--type", "bug", "--title", "violin ferry",
                                      *BUG_FLAGS, "--origin", "regression",
                                      "--origin-source", "US0001", "--root", r])
            self.assertEqual(0, rc, out)
            self.assertNotIn("named no origin", out)
            self.assertEqual("regression (US0001)",
                             _origin(self.new_bugs(root, before, 1, out)[0]))
            before = set(_bugs(root))
            rc, out = _run(artifact, ["new", "--type", "bug", "--title", "marble orchard",
                                      *BUG_FLAGS, "--root", r])
            self.assertEqual(0, rc, out)
            self.assertIn("warning: bug named no origin", out)
            self.assertRegex(_origin(self.new_bugs(root, before, 1, out)[0]),
                             r"^pre-existing \(\d{4}-\d{2}-\d{2}, derived")
            before = set(_bugs(root))
            rc, out = _run(artifact, ["new", "--type", "bug", "--title", "tundra lantern",
                                      *BUG_FLAGS, "--origin", "blame", "--origin-source", "x",
                                      "--root", r])
            self.assertEqual(2, rc, out)
            self.assertIn("regression|gap|pre-existing", out)
            self.assertEqual(before, set(_bugs(root)))
            # 4. `artifact.py batch`: one supplied, one derived.
            item = {"severity": "Medium", "summary": "s s s s", "steps": "1. x", "fix": "y",
                    "affects": "src/collide.py", "points": 1, "reach": REACH,
                    "invariant": "No body passes a seam on any path"}
            (root / "b.json").write_text(json.dumps([
                {**item, "title": "copper heron", "origin": "gap (US0001)"},
                {**item, "title": "saffron kettle"}]), encoding="utf-8")
            before = set(_bugs(root))
            rc, out = _run(artifact, ["batch", "--type", "bug", "--spec", str(root / "b.json"),
                                      "--root", r])
            self.assertEqual(0, rc, out)
            got = sorted(_origin(p) or "" for p in self.new_bugs(root, before, 2, out))
            self.assertEqual("gap (US0001)", got[0])
            self.assertRegex(got[1], r"^pre-existing \(\d{4}-\d{2}-\d{2}, derived")
            # ... and warned of, naming the derived item alone, as `new` warns (BG2004).
            self.assertEqual(re.findall(r"warning: (.*)bug named no origin", out),
                             ["item 2 (saffron kettle): "], out)
            # 5. `triage.py apply`: pre-existing, on the Issue's own date.
            rc, out = _run(artifact, ["new", "--type", "issue", "--title", "crates vanish",
                                      "--summary", "Crates fall through the floor on load.",
                                      "--root", r])
            self.assertEqual(0, rc, out)
            iid = re.search(r"IS-?\d+", out).group(0)
            ipath = sdlc_md.find_by_id(root, iid)[0]
            itext = ipath.read_text(encoding="utf-8")
            ipath.write_text(re.sub(r"(> \*\*(?:Created|Date):\*\* )\d{4}-\d{2}-\d{2}",
                                    r"\g<1>2026-10-02", itext), encoding="utf-8")
            before = set(_bugs(root))
            rc, out = _run(triage, ["apply", "--issue", iid, "--skip-personas", "--root", r,
                                    "--bug", "seam gap|2|High|src/floor.py"])
            self.assertEqual(0, rc, out)
            self.assertEqual("pre-existing (2026-10-02)",
                             _origin(self.new_bugs(root, before, 1, out)[0]))
            # 6. `critic.py record`: the carry at the review cap maps the finding's tag.
            run_state.open_run(root, batch=["US0001", "US0002"], goal="g")
            before = set(_bugs(root))
            for issues in ("[new] the parser drops a row",
                           "[regression] it now drops the last row; [new] and the first"):
                rc, out = _run(critic, ["record", "--unit", "US0001", "--verdict", "REJECT",
                                        "--reviewer", "rev-a", "--author", "builder",
                                        "--issues", issues, "--root", r])
                self.assertEqual(0, rc, out)
            self.assertEqual("regression (US0001)",
                             _origin(self.new_bugs(root, before, 1, out)[0]))
            for findings, pre, want in (
                    (["[regression] a"], [], "regression"), (["[new] a"], [], "gap"),
                    (["[gap] a"], [], "gap"), (["[pre-existing] a"], [], "pre-existing"),
                    (["BLOCKING: [Regression] a", "[new] b"], [], "regression"),
                    (["an untagged one"], ["[pre-existing] b"], "gap"),
                    ([], ["[pre-existing] BG0001"], "pre-existing")):
                self.assertEqual(want, critic.carried_origin(findings, pre), findings)
            # 7-9. The library writers with no filer to ask: the red-run filer, the coverage
            # filer and the lesson filer, each through the funnel, which derives it.
            before = set(_bugs(root))
            gate._file_regression(r, [], "4242", ["tests/test_collide.py::test_x"],
                                  ["tests/test_collide.py::test_x"])
            with mock.patch.object(command_audit, "coverage_findings", return_value=[
                    {"token": "artifact.py frob", "severity": "medium",
                     "detail": "The frob verb is undocumented"}]):
                command_audit.file_coverage_findings(r)
            prop = {"type": "bug", "id": "LC-999", "lesson_title": "a lesson", "count": 2,
                    "title": "Lesson LC-999 repeated", "evidence": "Seen twice in the run.",
                    "units": ["US0001"]}
            # The lesson filer's Affects names src/collide.py without its test, so the filer
            # notes the understated footprint; captured and asserted, never printed (BG2014).
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                file_finding.file_finding(r, "bug", prop["title"], lessons._proposal_fields(
                    prop, "src/collide.py", None, 2))
            self.assertIn("the footprint was understated", err.getvalue())
            for path in self.new_bugs(root, before, 3, "library writers"):
                self.assertRegex(_origin(path) or "", r"^pre-existing \(\d{4}-\d{2}-\d{2}, "
                                 r"derived", path.name)
            # Every bug any writer produced carries a valid origin.
            for path in _bugs(root):
                self.assertEqual([], validate.bug_origin_gaps(path.read_text("utf-8")),
                                 path.name)
        self.assert_validate_reports_origin()

    def assert_validate_reports_origin(self) -> None:
        """`validate.py check` reports `bug-origin` for an open bug under the reach rule whose
        Origin is missing or outside the vocabulary, and not for a valid one, a legacy one or a
        closed one."""
        body = ("\n## Summary\n\nRows are dropped on load, see scripts/a.py:12.\n\n## Reach\n\n"
                "- scripts/a.py:load\n\n## Acceptance Criteria\n\n- [ ] **AC1 (invariant)** On "
                "every path in the reach no row is dropped\n  - **Verify:** pytest "
                "tests/test_a.py::T::test_rows\n")

        #: The earlier writer's shape: no Reach heading and no invariant label.
        legacy = ("\n## Summary\n\nRows are dropped on load, see scripts/a.py:12.\n\n"
                  "## Acceptance Criteria\n\n- [ ] **AC1** no row is dropped\n")

        def bug(bid: str, origin: str | None, created: str = "2026-12-20",
                status: str = "Open", shape: str = body) -> tuple[str, str]:
            line = f"> **Origin:** {origin}\n" if origin is not None else ""
            return (f"{bid}-rows.md", f"# {bid}: Rows are dropped\n\n> **Status:** {status}\n"
                    f"> **Severity:** Medium\n> **Created:** {created}\n{line}{shape}")
        files = [bug("BG0001", None), bug("BG0002", "blame (US0001)"), bug("BG0003", ""),
                 bug("BG0004", "regression (US0001)"), bug("BG0005", "pre-existing (2026-10)"),
                 bug("BG0006", None, shape=legacy),
                 bug("BG0007", None, status="Fixed")]
        with tempfile.TemporaryDirectory() as d:
            bugs = Path(d) / "sdlc-studio" / "bugs"
            bugs.mkdir(parents=True)
            for name, text in files:
                (bugs / name).write_text(text, encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                validate.main(["check", "--root", d, "--type", "bug", "--format", "json"])
            hits = sorted(Path(v["file"]).name.split("-")[0]
                          for v in json.loads(out.getvalue())["violations"]
                          if v["rule"] == "bug-origin")
        self.assertEqual(["BG0001", "BG0002", "BG0003"], hits)
        self.assertIn("outside the vocabulary", validate.bug_origin_gaps(files[1][1])[0][1])


class ReportOriginTests(_Base):
    def test_the_report_counts_findings_raised_in_the_run_by_origin(self) -> None:
        """AC3. A run that raised a bug of each origin, one legacy bug with none and one whose
        origin was derived: the operator summary counts its filed bugs by origin, the legacy and
        derived ones as unrecorded, and prints the counts. MUTANT: count the legacy bug under an
        origin; MUTANT: count a derived origin as recorded; MUTANT: drop the line from the
        page."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            bugs = root / "sdlc-studio" / "bugs"
            bugs.mkdir(parents=True)
            crs = root / "sdlc-studio" / "change-requests"
            crs.mkdir(parents=True)
            for n, origin in enumerate(("regression (US0001)", "gap (US0002)",
                                        "gap (US0003)", "pre-existing (2026-10)", None,
                                        "blame (US0004)",
                                        f"pre-existing (2026-12-14, "
                                        f"{validate.DERIVED_ORIGIN_MARK})"), 1):
                line = f"> **Origin:** {origin}\n" if origin else ""
                (bugs / f"BG000{n}-b.md").write_text(
                    f"# BG000{n}: b\n\n> **Status:** Open\n{line}", encoding="utf-8")
            (crs / "CR0001-c.md").write_text("# CR0001: c\n\n> **Status:** Proposed\n",
                                             encoding="utf-8")
            filed = ["BG0001", "BG0002", "BG0003", "BG0004", "BG0005", "BG0006", "BG0007",
                     "CR0001"]
            counts = sprint_report.findings_by_origin(root, filed)
            # The derived pre-existing (BG0007) is unrecorded: a filer who named nothing does
            # not skew the trend.
            self.assertEqual({"regression": 1, "gap": 2, "pre-existing": 1, "unrecorded": 3},
                             counts)
            self.assertEqual({"regression": 0, "gap": 0, "pre-existing": 0, "unrecorded": 0},
                             sprint_report.findings_by_origin(root, []))
            with mock.patch.object(sprint_report, "_open_findings", return_value=(filed, [])), \
                    mock.patch.object(sprint_report, "_run_record", return_value={}):
                s = sprint_report.operator_summary(root, "RETRO0001", rep={"ok": True})
        self.assertEqual(counts, s["filed_by_origin"])
        page = sprint_report.render_operator_summary(s)
        self.assertIn("Filed bugs by origin: regression 1, gap 2, pre-existing 1, "
                      "unrecorded 3", page)


def test_origin_is_derived_from_a_critic_tag_in_the_title() -> None:
    """BG2005. A bug filed with no origin is never refused (D0726): its origin is derived from a
    critic tag (`file_finding.ORIGIN_BY_TAG`) in the title or the summary, the gravest tag
    winning, else pre-existing; the source is any `origin_source` given, else the filing date,
    followed by the derived mark; and the filer is warned once the bug is written. Every path is
    driven through `file_finding.py file`, by flags and by fields file; `artifact.py new` and
    `batch` each derive one from a title tag. MUTANT: `derived = None`; MUTANT: read the title alone; MUTANT: map `[new]` to
    regression; MUTANT: put `[gap]` before `[regression]`; MUTANT: drop `origin_source`."""
    mark = re.escape(validate.DERIVED_ORIGIN_MARK)
    plain = "A body falls through the floor tile."
    flags = list(BUG_FLAGS)
    summary_at = flags.index("--summary") + 1
    item = {"severity": "Medium", "steps": "1. x", "fix": "y", "affects": "src/collide.py",
            "points": 1, "reach": REACH, "invariant": "No body passes a seam on any path"}
    day = r"\d{4}-\d{2}-\d{2}"
    # (title, summary, origin_source, expected origin, expected source pattern)
    cases = (
        ("[regression] crates drop through the seam", plain, "", "regression", day),
        ("[new] the seam check skips sloped tiles", plain, "", "gap", day),
        ("[gap] no test drops a crate on a slope", plain, "", "gap", day),
        ("[pre-existing] the floor seam predates the unit", plain, "", "pre-existing", day),
        ("crates drop through the ramp", "[regression] the ramp lost its collider", "",
         "regression", day),
        ("[gap] [regression] both tags on the ledge", plain, "", "regression", day),
        ("[regression] the stair seam came back", plain, "US0001", "regression", "US0001"),
        ("an untagged hole in the roof", plain, "", "pre-existing", day),
    )
    env = {run_state.TRANSCRIPTS_ENV: "/nonexistent-transcripts-for-tests",
           "SDLC_TRIAGE_SESSION": "finding-origin-session"}
    # Each writer files into its own project, so the duplicate lens never reads one writer's
    # filing of a title as a duplicate of another's.
    with mock.patch.dict(os.environ, env), tempfile.TemporaryDirectory() as d:
        flag_root, doc_root, root = (_project(f"{d}/{k}") for k in ("flags", "doc", "artifact"))

        def filed(module, argv: list[str], how: str) -> str:
            root = Path(argv[-1])
            before = set(_bugs(root))
            rc, out = _run(module, argv)
            assert rc == 0, f"{how}: {out}"
            made = [b for b in _bugs(root) if b not in before]
            assert len(made) == 1, f"{how}: {out}"
            assert re.search(r"warning: bug named no origin.*confirm it", out), f"{how}: {out}"
            return _origin(made[0]) or ""

        for n, (title, summary, source, value, src) in enumerate(cases):
            want = rf"^{value} \({src}, {mark}\)$"
            extra = ["--origin-source", source] if source else []
            argv = list(flags)
            argv[summary_at] = summary
            got = filed(file_finding, ["file", "--type", "bug", "--title", title, *argv, *extra,
                                       "--root", str(flag_root)], f"flags {n}")
            assert re.match(want, got), f"flags {n} {title!r}: {got!r}"
            doc = {**item, "type": "bug", "title": title, "summary": summary}
            if source:
                doc["origin_source"] = source
            (doc_root / "f.json").write_text(json.dumps(doc), encoding="utf-8")
            got = filed(file_finding, ["file", "--fields-file", str(doc_root / "f.json"),
                                       "--root", str(doc_root)], f"fields file {n}")
            assert re.match(want, got), f"fields file {n} {title!r}: {got!r}"
        # `artifact.py new` and `batch` funnel through the same derivation.
        got = filed(artifact, ["new", "--type", "bug", "--title", "[regression] a new seam",
                               *BUG_FLAGS, "--root", str(root)], "artifact new")
        assert re.match(rf"^regression \({day}, {mark}\)$", got), got
        (root / "b.json").write_text(json.dumps([
            {**item, "summary": "s s s s", "title": "[new] a batch seam"}]), encoding="utf-8")
        before = set(_bugs(root))
        rc, out = _run(artifact, ["batch", "--type", "bug", "--spec", str(root / "b.json"),
                                  "--root", str(root)])
        assert rc == 0, out
        made = [b for b in _bugs(root) if b not in before]
        assert len(made) == 1, out
        assert re.match(rf"^gap \({day}, {mark}\)$", _origin(made[0]) or ""), out
        assert "named no origin" in out, out


if __name__ == "__main__":
    unittest.main()
