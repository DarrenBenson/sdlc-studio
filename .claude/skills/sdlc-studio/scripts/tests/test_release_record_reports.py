"""A release record names only the signed reports the release shipped: a later record leaves out
the reports already signed at the tag the first record was cut after, as the first record did.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/release_cut.py
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402

SCRIPT = Path(__file__).resolve().parent.parent / "release_cut.py"
RECORD = "sdlc-studio/reports/releases.jsonl"
CHANGELOG = "# Changelog\n\n## [Unreleased]\n\n## [0.9.0] - 2026-01-01\n\n- old\n"


def _git(root: Path, *argv: str) -> str:
    return gitutil.git(list(argv), root, text=True).stdout.strip()


def _commit(root: Path, message: str) -> None:
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "--allow-empty", "-m", message)


def _cut(root: Path, version: str) -> subprocess.CompletedProcess:
    """`release_cut.py changelog-cut` as a subprocess, confined to the fixture."""
    return subprocess.run([sys.executable, "-B", str(SCRIPT), "--root", str(root),
                           "changelog-cut", "--version", version],
                          capture_output=True, text=True, env=gitutil.git_env(),
                          timeout=300, check=False)


def _project(case: unittest.TestCase, tagged: bool) -> Path:
    """A repository with RPT0001 and RPT0002 signed and committed, tagged `v1.0.0` when
    `tagged`, then RPT0003 signed after it: the state before any record exists."""
    d = tempfile.TemporaryDirectory(prefix="release_record_reports_")
    case.addCleanup(d.cleanup)
    root = Path(d.name)
    (root / "CHANGELOG.md").write_text(CHANGELOG, encoding="utf-8")
    _git(root, "init", "-q")
    _sign(root, "RPT0001", "2026-01-02T10:00:00Z")
    _sign(root, "RPT0002", "2026-01-03T10:00:00Z")
    _commit(root, "the 1.0.0 reports")
    if tagged:
        _git(root, "tag", "v1.0.0")
    _sign(root, "RPT0003", "2026-01-04T10:00:00Z")
    return root


def _sign(root: Path, rid: str, at: str) -> None:
    """A signed report of record: only its id and its signature matter to the release record."""
    d = root / "sdlc-studio" / "reports"
    d.mkdir(parents=True, exist_ok=True)
    rep = {"report_id": rid, "signature": {"principal": "operator", "signed_at": at}}
    (d / f"{rid}.json").write_text(json.dumps(rep), encoding="utf-8")


def _records(root: Path) -> list[dict]:
    return [json.loads(x) for x in (root / RECORD).read_text(encoding="utf-8").splitlines()]


def _released(case: unittest.TestCase, root: Path, version: str, tag: str) -> None:
    """Cut `version`, commit the cut and tag it."""
    r = _cut(root, version)
    case.assertEqual(r.returncode, 0, r.stdout + r.stderr)
    _commit(root, f"release {version}")
    _git(root, "tag", tag)


class ReleaseRecordReportsTests(unittest.TestCase):
    def test_a_later_record_names_only_reports_since_the_previous_release(self) -> None:
        """AC1. RPT0001 and RPT0002 are signed at v1.0.0, the 1.1.0 record (previous v1.0.0)
        names RPT0003, and RPT0004 is signed after v1.1.0: the 1.2.0 record names RPT0004 alone,
        and the 1.1.0 line is left as it was."""
        root = _project(self, tagged=True)
        _released(self, root, "1.1.0", "v1.1.0")
        first = (root / RECORD).read_text(encoding="utf-8")
        self.assertEqual([(rec["version"], rec["previous"], rec["reports"])
                          for rec in _records(root)], [("1.1.0", "v1.0.0", ["RPT0003"])])
        _sign(root, "RPT0004", "2026-01-05T10:00:00Z")
        r = _cut(root, "1.2.0")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        later = _records(root)[-1]
        self.assertEqual((later["version"], later["previous"], later["reports"]),
                         ("1.2.0", "v1.1.0", ["RPT0004"]))
        self.assertTrue((root / RECORD).read_text(encoding="utf-8").startswith(first))
        self.assertEqual(len(_records(root)), 2)

    def test_the_first_record_and_an_untagged_project_are_unchanged(self) -> None:
        """AC2. The first record leaves out the reports signed at the previous tag's commit; an
        untagged project's first record names every signed report, and its next record, whose
        first record names no previous tag, names only the report no record names."""
        tagged = _project(self, tagged=True)
        r = _cut(tagged, "1.1.0")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual([(rec["previous"], rec["reports"]) for rec in _records(tagged)],
                         [("v1.0.0", ["RPT0003"])])

        untagged = _project(self, tagged=False)
        r = _cut(untagged, "1.1.0")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual([(rec["previous"], rec["reports"]) for rec in _records(untagged)],
                         [(None, ["RPT0001", "RPT0002", "RPT0003"])])
        _commit(untagged, "release 1.1.0")
        _sign(untagged, "RPT0004", "2026-01-05T10:00:00Z")
        r = _cut(untagged, "1.2.0")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual([(rec["previous"], rec["reports"]) for rec in _records(untagged)],
                         [(None, ["RPT0001", "RPT0002", "RPT0003"]), ("1.1.0", ["RPT0004"])])

    def test_a_report_signed_between_a_later_cut_and_its_tag_ships_with_the_next(self) -> None:
        """The tag left out is the one the first record names, never the newest: RPT0005, signed
        after the 1.2.0 cut and committed before the v1.2.0 tag, is named by the 1.3.0 record."""
        root = _project(self, tagged=True)
        _released(self, root, "1.1.0", "v1.1.0")
        _sign(root, "RPT0004", "2026-01-05T10:00:00Z")
        r = _cut(root, "1.2.0")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        _sign(root, "RPT0005", "2026-01-06T10:00:00Z")
        _commit(root, "release 1.2.0")
        _git(root, "tag", "v1.2.0")
        _sign(root, "RPT0006", "2026-01-07T10:00:00Z")
        r = _cut(root, "1.3.0")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual([(rec["version"], rec["previous"], rec["reports"])
                          for rec in _records(root)],
                         [("1.1.0", "v1.0.0", ["RPT0003"]), ("1.2.0", "v1.1.0", ["RPT0004"]),
                          ("1.3.0", "v1.2.0", ["RPT0005", "RPT0006"])])

    def test_a_later_cut_refuses_when_the_first_records_tag_is_gone(self) -> None:
        """The tag the first record names as previous, deleted since, refuses the next cut by
        name, writing nothing, rather than naming its reports as shipped again."""
        root = _project(self, tagged=True)
        _released(self, root, "1.1.0", "v1.1.0")
        _git(root, "tag", "-d", "v1.0.0")
        record = (root / RECORD).read_bytes()
        changelog = (root / "CHANGELOG.md").read_bytes()
        _sign(root, "RPT0004", "2026-01-05T10:00:00Z")
        r = _cut(root, "1.2.0")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("changelog-cut refused: ", r.stderr)
        self.assertIn("the tag v1.0.0", r.stderr)
        self.assertEqual((root / RECORD).read_bytes(), record)
        self.assertEqual((root / "CHANGELOG.md").read_bytes(), changelog)


if __name__ == "__main__":
    unittest.main()
