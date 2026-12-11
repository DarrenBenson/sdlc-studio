"""`sprint.py spend-correction`: a corrected spend for a sealed run, kept in a tracked ledger.

A run whose meter read wrong is closed and signed with that reading. `record` appends one
correction row to the ledger beside the reports and `show` prints the run's original reading
with its current correction. Neither may write a sealed file: the report page, its JSON, the
run archive or the tracked record that carries the signature. These tests drive the shipped CLI
against a temporary tree and hash every sealed file before and after.
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
import sprint  # noqa: E402
import sprint_report as sr  # noqa: E402
from lib import run_state, spend_corrections  # noqa: E402

RUN = "RUN-01TESTRUN"
REPORT = "RPT0007"


def _page(fingerprint: str = "") -> dict:
    """A filed report page whose Estimates section states the run's dollars and priced tokens."""
    page = {"schema": sr.SCHEMA, "report_id": REPORT, "run_id": RUN,
            "generated_at": "2026-12-01T00:00:00Z", "sections": [
                {"key": "estimates", "title": "Estimates", "figures": {}, "rows": [
                    {"est_measure": {"key": "est_measure", "value": "Priced cost"},
                     "est_actual": {"key": "est_actual", "value": 0}},
                    {"est_measure": {"key": "est_measure", "value": "Dollar cost"},
                     "est_actual": {"key": "est_actual", "value": "$0.00"}}]}]}
    page["fingerprint"] = fingerprint or sr.fingerprint(page)
    return page


class SpendCorrectionTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        reports = self.root / "sdlc-studio" / "reports"
        (reports / "runs").mkdir(parents=True)
        page = _page()
        signature = {"principal": "An Operator", "signed_at": "2026-12-01T01:00:00Z",
                     "report": REPORT, "fingerprint": page["fingerprint"]}
        page["signature"] = signature
        self.page_json = reports / f"{REPORT}.json"
        self.page_json.write_text(json.dumps(page, indent=2) + "\n", encoding="utf-8")
        self.page_md = reports / f"{REPORT}-sprint-report-run-01testrun.md"
        self.page_md.write_text(f"# {REPORT}: Sprint report\n\nSigned.\n", encoding="utf-8")
        rec = {"schema": 1, "run_id": RUN, "outcome": run_state.PARTIAL, "report": REPORT,
               "signature": signature}
        self.tracked = run_state.tracked_path(self.root, RUN)
        self.tracked.write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8")
        self.archive = run_state.archive_path(self.root, RUN)
        self.archive.parent.mkdir(parents=True)
        self.archive.write_text(json.dumps(rec) + "\n", encoding="utf-8")
        self.ledger = self.root / spend_corrections.LEDGER_REL

    def tearDown(self):
        self._tmp.cleanup()

    def _run(self, *argv: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = sprint.main(["spend-correction", *argv, "--root", str(self.root)])
        return rc, out.getvalue(), err.getvalue()

    def _record(self, run=RUN, usd="12.34", priced="5000000", basis="session transcripts",
                reason="the meter read a frozen transcript", author="Dani Okafor"):
        argv = ["record", "--run", run, "--usd", usd, "--priced", priced,
                "--basis", basis, "--reason", reason]
        if author is not None:
            argv += ["--author", author]
        return self._run(*argv)

    def _sealed_hashes(self) -> dict:
        return {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                for p in (self.page_md, self.page_json, self.archive, self.tracked)}

    def _signature_verifies(self) -> bool:
        page = json.loads(self.page_json.read_text(encoding="utf-8"))
        rec = json.loads(self.tracked.read_text(encoding="utf-8"))
        return (sr.fingerprint(page) == page["fingerprint"] == page["signature"]["fingerprint"]
                == rec["signature"]["fingerprint"])

    def test_record_appends_and_leaves_sealed_files_unchanged(self):
        before = self._sealed_hashes()
        self.assertTrue(self._signature_verifies())
        rc, out, err = self._record()
        self.assertEqual(rc, 0, err)
        self.assertEqual(self._sealed_hashes(), before)
        self.assertTrue(self._signature_verifies())
        lines = self.ledger.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 1)
        row = json.loads(lines[0])
        self.assertEqual(row["run"], RUN)
        self.assertEqual(row["usd"], 12.34)
        self.assertEqual(row["priced"], 5000000)
        self.assertEqual(row["basis"], "session transcripts")
        self.assertEqual(row["reason"], "the meter read a frozen transcript")
        self.assertEqual(row["author"], "Dani Okafor")
        self.assertRegex(row["at"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
        self.assertIn(RUN, out)
        # A second record APPENDS: the first row stays byte for byte, the seal still holds.
        rc, _out, err = self._record(usd="13", priced="6000000")
        self.assertEqual(rc, 0, err)
        again = self.ledger.read_text(encoding="utf-8").splitlines()
        self.assertEqual(again[0], lines[0])
        self.assertEqual(len(again), 2)
        self.assertEqual(self._sealed_hashes(), before)

    def test_record_refuses_bad_input_and_writes_nothing(self):
        open_rec = json.loads(self.tracked.read_text(encoding="utf-8"))
        open_rec.update(outcome=run_state.RUNNING)
        open_run = run_state.tracked_path(self.root, "RUN-01OPENRUN")
        open_run.write_text(json.dumps({**open_rec, "run_id": "RUN-01OPENRUN"}),
                            encoding="utf-8")
        unsigned = run_state.tracked_path(self.root, "RUN-01UNSIGNED")
        unsigned.write_text(json.dumps({"run_id": "RUN-01UNSIGNED", "outcome": "partial",
                                        "report": REPORT}), encoding="utf-8")
        cases = [
            ({"run": "RUN-01OPENRUN"}, "not sealed"),
            ({"run": "RUN-01UNSIGNED"}, "not sealed"),
            ({"run": "RUN-01NOSUCH"}, "no tracked run record"),
            ({"run": "../../etc/passwd"}, "--run"),
            ({"usd": "-1"}, "--usd"),
            ({"usd": "twelve"}, "--usd"),
            ({"usd": "nan"}, "--usd"),
            ({"usd": "inf"}, "--usd"),
            ({"priced": "-5"}, "--priced"),
            ({"priced": "lots"}, "--priced"),
            ({"priced": "1.5"}, "--priced"),
            ({"priced": "\u00b2"}, "--priced"),
            ({"basis": "   "}, "--basis"),
            ({"basis": ""}, "--basis"),
            ({"reason": ""}, "--reason"),
            ({"reason": " \t"}, "--reason"),
            ({"author": " "}, "--author"),
        ]
        before = self._sealed_hashes()
        for kwargs, fault in cases:
            with self.subTest(**kwargs):
                rc, _out, err = self._record(**kwargs)
                self.assertEqual(rc, 2, err)
                self.assertIn(fault, err)
                self.assertFalse(self.ledger.exists(), f"{kwargs} wrote the ledger")
        self.assertEqual(self._sealed_hashes(), before)
        # An existing ledger is left byte for byte as it was by a refused record.
        rc, _out, err = self._record()
        self.assertEqual(rc, 0, err)
        kept = self.ledger.read_bytes()
        rc, _out, err = self._record(usd="-3")
        self.assertEqual(rc, 2)
        self.assertEqual(self.ledger.read_bytes(), kept)

    def test_show_prints_current_and_superseded_corrections(self):
        self.assertEqual(self._record(usd="10.5", priced="4000000", basis="first basis",
                                      reason="first reason")[0], 0)
        self.assertEqual(self._record(usd="20.25", priced="8000000", basis="second basis",
                                      reason="second reason")[0], 0)
        before = self.ledger.read_bytes()
        rc, out, err = self._run("show", "--run", RUN)
        self.assertEqual(rc, 0, err)
        self.assertIn("original", out)
        self.assertIn("$0.00", out)
        current = out[out.index("current"):out.index("superseded")]
        self.assertIn("$20.25", current)
        self.assertIn("8,000,000", current)
        self.assertIn("second basis", current)
        self.assertIn("second reason", current)
        self.assertRegex(current, r"\d{4}-\d\d-\d\dT")
        self.assertNotIn("$10.50", current)
        superseded = out[out.index("superseded"):]
        self.assertIn("$10.50", superseded)
        self.assertIn("first basis", superseded)

        rc, out, err = self._run("show", "--run", RUN, "--format", "json")
        self.assertEqual(rc, 0, err)
        got = json.loads(out)
        self.assertEqual(got["run"], RUN)
        self.assertEqual(got["original"], {"report": REPORT, "usd": "$0.00", "priced": 0})
        self.assertEqual(got["current"]["usd"], 20.25)
        self.assertEqual(got["current"]["basis"], "second basis")
        self.assertEqual(got["current"]["reason"], "second reason")
        self.assertTrue(got["current"]["at"])
        self.assertEqual([r["usd"] for r in got["superseded"]], [10.5])
        self.assertEqual(self.ledger.read_bytes(), before)
        self.assertEqual(len(before.decode("utf-8").splitlines()), 2)

    def test_show_with_no_correction_and_unknown_run(self):
        rc, out, _err = self._run("show", "--run", RUN, "--format", "json")
        self.assertEqual(rc, 0)
        self.assertIsNone(json.loads(out)["current"])
        rc, _out, err = self._run("show", "--run", "RUN-01NOSUCH")
        self.assertEqual(rc, 2)
        self.assertIn("no tracked run record", err)


if __name__ == "__main__":
    unittest.main()
