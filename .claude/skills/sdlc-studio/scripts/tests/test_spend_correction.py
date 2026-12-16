"""`sprint.py spend-correction`: a corrected spend for a sealed run, kept in a tracked ledger.

A run whose meter read wrong is closed and signed with that reading. `record` appends one
correction row to the ledger beside the reports and `show` prints the run's original reading
with its current correction. Neither may write a sealed file: the report page, its JSON, the
run archive or the tracked record that carries the signature. These tests drive the shipped CLI
against a temporary tree and hash every sealed file before and after.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/spend_corrections.py
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import sys
import tempfile
import threading
import unittest
from unittest import mock
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
import sprint  # noqa: E402
import sprint_report as sr  # noqa: E402
from lib import run_state, sdlc_md, spend_corrections  # noqa: E402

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


class _SealedRunFixture(unittest.TestCase):
    """A temporary tree holding one sealed, signed run and its filed report."""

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


class SpendCorrectionTests(_SealedRunFixture):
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


class LedgerConcurrencyTests(_SealedRunFixture):
    def test_concurrent_records_both_land(self):
        """Recorder A reads the ledger, then waits up to a second for recorder B to finish
        before writing. Without a lock across the read and the write, B writes in that gap
        and A's write drops B's row; with one, B waits for A and both rows land."""
        read_done, b_done = threading.Event(), threading.Event()
        real_read = spend_corrections.read_rows

        def slow_read(root):
            rows = real_read(root)
            if threading.current_thread().name == "recorder-a":
                read_done.set()
                b_done.wait(1.0)
            return rows

        results = {}

        def recorder(name, usd):
            # The library call, not the CLI: redirecting stdout is process-wide, not per thread.
            try:
                results[name] = spend_corrections.record(
                    self.root, RUN, usd, "1000", "transcripts", "a frozen meter", name)
            except Exception as exc:  # noqa: BLE001 - reported by the assertion below
                results[name] = exc
            finally:
                if name == "recorder-b":
                    b_done.set()

        a = threading.Thread(target=recorder, args=("recorder-a", "11"), name="recorder-a")
        b = threading.Thread(target=recorder, args=("recorder-b", "22"), name="recorder-b")
        with mock.patch.object(spend_corrections, "read_rows", slow_read):
            a.start()
            self.assertTrue(read_done.wait(5.0), "recorder A never read the ledger")
            b.start()
            a.join(10.0)
            b.join(10.0)
        self.assertFalse(a.is_alive() or b.is_alive(), "a recorder did not finish")
        for name in ("recorder-a", "recorder-b"):
            self.assertIsInstance(results.get(name), dict, results.get(name))
        rows = [json.loads(line) for line in
                self.ledger.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(sorted(r["usd"] for r in rows), [11.0, 22.0])

    def test_a_lock_not_taken_is_refused_and_writes_nothing(self):
        @contextlib.contextmanager
        def busy(_root, timeout=10.0):
            raise sdlc_md.AllocationLockTimeout("could not take the allocation lock: busy")
            yield  # pragma: no cover - never reached

        with mock.patch.object(sdlc_md, "allocation_lock", busy):
            rc, _out, err = self._record()
        self.assertEqual(rc, 2, err)
        self.assertIn("could not take the allocation lock", err)
        self.assertIn("Nothing was written", err)
        self.assertFalse(self.ledger.exists())


class LedgerRefusalTests(_SealedRunFixture):
    def test_an_open_run_is_refused_as_open(self):
        """A run still open in the run state has no tracked record yet; the refusal says it is
        open, not that it is unknown."""
        open_id = "RUN-01OPENRUN"
        run_state.write(self.root, {"schema": 1, "run_id": open_id,
                                    "outcome": run_state.RUNNING})
        for argv in (["record", "--run", open_id, "--usd", "1", "--priced", "1",
                      "--basis", "b", "--reason", "r", "--author", "A"],
                     ["show", "--run", open_id]):
            with self.subTest(verb=argv[0]):
                rc, _out, err = self._run(*argv)
                self.assertEqual(rc, 2, err)
                self.assertIn(f"{open_id} is open", err)
                self.assertNotIn("no tracked run record", err)
        self.assertFalse(self.ledger.exists())
        # A tracked record still running is refused as open too, and as not sealed.
        rec = json.loads(self.tracked.read_text(encoding="utf-8"))
        tracked_open = "RUN-01TRACKEDOPEN"
        run_state.tracked_path(self.root, tracked_open).write_text(
            json.dumps({**rec, "run_id": tracked_open, "outcome": run_state.RUNNING}),
            encoding="utf-8")
        rc, _out, err = self._record(run=tracked_open)
        self.assertEqual(rc, 2, err)
        self.assertIn(f"{tracked_open} is open", err)
        self.assertIn("not sealed", err)
        # A different open run does not make an unknown id read as open.
        rc, _out, err = self._record(run="RUN-01NOSUCH")
        self.assertEqual(rc, 2, err)
        self.assertIn("no tracked run record", err)
        self.assertNotIn("is open", err)
        # A run state that does not parse is not a reason to refuse differently.
        run_state.path(self.root).write_text("{not json", encoding="utf-8")
        rc, _out, err = self._record(run=open_id)
        self.assertEqual(rc, 2, err)
        self.assertIn("no tracked run record", err)
        self.assertFalse(self.ledger.exists())


class LedgerEdgeTests(_SealedRunFixture):
    def test_damaged_ledger_default_author_newline_and_order_are_pinned(self):
        self.ledger.parent.mkdir(parents=True, exist_ok=True)
        # A damaged ledger is refused naming the line, and left byte for byte.
        for damaged, bad_line in ((b"not json\n", 1),
                                  (b'{"run": "RUN-01X", "usd": 1}\n[1, 2]\n', 2)):
            with self.subTest(damaged=damaged):
                self.ledger.write_bytes(damaged)
                for argv in (("record", "--run", RUN, "--usd", "1", "--priced", "1",
                              "--basis", "b", "--reason", "r", "--author", "A"),
                             ("show", "--run", RUN)):
                    rc, _out, err = self._run(*argv)
                    self.assertEqual(rc, 2, err)
                    self.assertIn(f"line {bad_line} is not a correction row", err)
                    self.assertEqual(self.ledger.read_bytes(), damaged)
        self.ledger.unlink()

        # With no --author the git user name is recorded; with none set, record refuses.
        with mock.patch.object(run_state, "git_identity", return_value={"name": "Git Person"}):
            rc, _out, err = self._record(author=None)
        self.assertEqual(rc, 0, err)
        self.assertEqual(json.loads(self.ledger.read_text(encoding="utf-8"))["author"],
                         "Git Person")
        kept = self.ledger.read_bytes()
        for identity in ({"name": "  "}, {}, None):
            with self.subTest(identity=identity), \
                    mock.patch.object(run_state, "git_identity", return_value=identity):
                rc, _out, err = self._record(author=None)
                self.assertEqual(rc, 2, err)
                self.assertIn("--author", err)
                self.assertEqual(self.ledger.read_bytes(), kept)

        # A last row with no trailing newline is completed, not joined to the next row.
        first = kept.rstrip(b"\n")
        self.ledger.write_bytes(first)
        rc, _out, err = self._record(usd="2")
        self.assertEqual(rc, 0, err)
        text = self.ledger.read_bytes()
        self.assertTrue(text.endswith(b"\n"))
        lines = text.split(b"\n")
        self.assertEqual(lines[0], first)
        self.assertEqual(len(text.splitlines()), 2)
        self.assertEqual(json.loads(lines[1])["usd"], 2.0)

        # Three rows: current is the newest; JSON lists superseded oldest first, text newest
        # first.
        self.assertEqual(self._record(usd="3")[0], 0)
        rc, out, err = self._run("show", "--run", RUN, "--format", "json")
        self.assertEqual(rc, 0, err)
        view = json.loads(out)
        self.assertEqual(view["current"]["usd"], 3.0)
        self.assertEqual([r["usd"] for r in view["superseded"]], [12.34, 2.0])
        rc, out, err = self._run("show", "--run", RUN)
        self.assertEqual(rc, 0, err)
        superseded = [line for line in out.splitlines() if "superseded:" in line]
        self.assertEqual(len(superseded), 2)
        self.assertIn("$2.00", superseded[0])
        self.assertIn("$12.34", superseded[1])


class CensusSubjectTests(unittest.TestCase):
    """The census credits this module to `lib/spend_corrections.py`, which it tests, not to
    ledger.py, which its prose names for the spend ledger (BG1987). The declared subject wins
    over the name count, and is the first marker in the file's head, the rule `gate.py` and
    the repository's census share."""

    def test_the_head_declares_spend_corrections(self):
        with mock.patch.object(sys, "path", [str(SCRIPTS)] + sys.path):
            import gate
        head = "\n".join(Path(__file__).read_text(encoding="utf-8").splitlines()[
            :gate._CENSUS_HEAD_LINES])
        m = gate._CENSUS_SUBJECT.search(head)
        self.assertIsNotNone(m, "no test-census-subject marker in the head")
        self.assertEqual(m.group(1), ".claude/skills/sdlc-studio/scripts/lib/spend_corrections.py")
        self.assertTrue((SCRIPTS.parents[3] / m.group(1)).is_file(), m.group(1))


if __name__ == "__main__":
    unittest.main()
