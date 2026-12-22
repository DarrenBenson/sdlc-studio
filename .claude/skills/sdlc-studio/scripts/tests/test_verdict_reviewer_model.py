"""A recorded verdict states the reviewing agent's model and harness, or `unknown`.

`critic.py record --from-verdict` reads the model id from the briefed reviewer agent's own
transcript, never from the main thread or configuration, and writes it after the writer tokens
of the row's `Source` cell with the harness. A store that gives neither records `unknown` and
still records. A row recorded before the tokens existed reads `unknown` and keeps its identity.

Every case drives the shipped `critic.py` in a throwaway project; transcripts are fixtures.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/verdict_provenance.py
from __future__ import annotations

import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loader  # noqa: E402
from test_critic_verdict_provenance import (  # noqa: E402
    _block, _brief, _critic, _env, _project, _session, _show_line)

critic = loader.load_script("critic")
MAIN_MODEL, REVIEWER_MODEL, DEFAULT_MODEL = ("claude-sonnet-5-5", "claude-haiku-5",
                                             "claude-opus-5-5")


def _retarget(t, agent, model: str | None) -> None:
    """Make every record of `agent`'s transcript (None: the main thread) name `model`, or none."""
    swap = f'"model":"{model}",' if model else ""
    t.files[agent] = [ln.replace(f'"model":"{DEFAULT_MODEL}",', swap) for ln in t.files[agent]]


class ReviewerModelTests(unittest.TestCase):

    def _bound(self, d: str, unit: str = "US0001"):
        base = Path(d)
        root, cwd, home = base / "proj", base / "elsewhere", base / "home"
        for p in (root, cwd, home):
            p.mkdir()
        _project(root, unit)
        path, stem, argv = _brief(cwd, root, unit)
        written = _block(unit, stem)
        path.write_text(written, encoding="utf-8")
        return base, root, cwd, home, path, argv, written

    def _record(self, cwd, root, argv, env):
        r = _critic(cwd, *argv, "--reviewer", "qa-seat", "--author", "builder (engineering)",
                    "--root", str(root), env=env)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        return r

    def test_a_bound_row_names_the_reviewing_agents_model_and_harness(self) -> None:
        """AC1. Mutants: the main thread's model written for the row; no model token; `show`
        silent on it."""
        with tempfile.TemporaryDirectory() as d:
            base, root, cwd, home, path, argv, written = self._bound(d)
            t = _session(base / "t", root, path, written)
            _retarget(t, None, MAIN_MODEL)
            _retarget(t, "r1", REVIEWER_MODEL)
            r = self._record(cwd, root, argv, _env(t.flush(), home))
            row = critic.read_verdicts(root)[-1]
            got = critic.row_models(row)
            self.assertEqual((REVIEWER_MODEL, "claude"), (got["reviewer_model"], got["harness"]))
            self.assertEqual(["harness:claude", f"reviewer-model:{REVIEWER_MODEL}"],
                             row["source"].split()[-2:])
            self.assertNotIn(MAIN_MODEL, row["source"])
            self.assertIn(REVIEWER_MODEL, r.stdout)
            line = _show_line(cwd, root, "US0001")
            self.assertIn(REVIEWER_MODEL, line)
            self.assertIn("claude", line)
            self.assertNotIn(MAIN_MODEL, line)

    def test_a_store_giving_no_model_records_unknown(self) -> None:
        """AC2. Mutants: a guessed model; a blank cell; the record refused."""
        with tempfile.TemporaryDirectory() as d:
            base, root, cwd, home, path, argv, written = self._bound(d)
            folder = _session(base / "t1", root, path, written).flush()
            r = self._record(cwd, root, argv, _env(folder, home, harness="cursor"))
            got = critic.row_models(critic.read_verdicts(root)[-1])
            self.assertEqual(("unknown", "cursor"), (got["reviewer_model"], got["harness"]))
            self.assertRegex(r.stdout, r"its model is unknown on cursor: cursor's store is not")
        with tempfile.TemporaryDirectory() as d:
            base, root, cwd, home, path, argv, written = self._bound(d)
            t = _session(base / "t2", root, path, written)
            _retarget(t, "r1", None)
            r = self._record(cwd, root, argv, _env(t.flush(), home))
            row = critic.read_verdicts(root)[-1]
            self.assertIn("reviewer-model:unknown", row["source"].split())
            self.assertIn("agent:r1", row["source"].split())
            self.assertEqual("unknown", critic.row_models(row)["reviewer_model"])
            self.assertRegex(r.stdout, r"model is unknown on claude: agent r1's transcript "
                                       r"names no model")

    def test_an_older_row_reads_unknown_and_its_identity_holds(self) -> None:
        """AC3. Mutants: an old row raising; Source or Issues read as a model; `Source` added to
        the identity digest."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            ledger = critic.verdicts_path(root)
            ledger.parent.mkdir(parents=True)
            ledger.write_text(
                "# Critic verdicts\n\n" + critic._TABLE
                + "| US0001 | APPROVE | qa-seat | eng-seat | 2026-01-01 | - | full | - | none |\n"
                + "| US0002 | APPROVE | qa-seat | eng-seat | 2026-01-01 | - | full "
                  "| sha256:0123456789abcdef x.txt session:s agent:a1 | none |\n"
                + "| US0003 | APPROVE | qa-seat | eng-seat | 2026-01-01 | - | full "
                  "| sha256:0123456789abcdef x.txt harness:claude reviewer-model:claude-opus-5-5 "
                  "| none |\n"
                + "| US0004 | APPROVE | qa-seat | eng-seat | 2026-01-01 | - | none |\n"
                + "| US0005 | APPROVE | qa-seat | eng-seat | 2026-01-01 | none |\n",
                encoding="utf-8")
            rows = {r["unit"]: r for r in critic.read_verdicts(root)}
            self.assertEqual(5, len(rows))
            for unit in ("US0001", "US0002", "US0004", "US0005"):
                got = critic.row_models(rows[unit])
                self.assertEqual(("unknown", "unknown"),
                                 (got["reviewer_model"], got["author_model"]), unit)
                self.assertEqual("unknown", got["harness"])
            self.assertEqual("claude-opus-5-5",
                             critic.row_models(rows["US0003"])["reviewer_model"])
            cells = ["US0001", "APPROVE", "qa-seat", "eng-seat", "2026-01-01", "", "full", "none"]
            digest = hashlib.sha256("\x1f".join(cells).encode()).hexdigest()[:16]
            self.assertEqual(digest, critic.row_identity(rows["US0001"]))
            self.assertEqual(critic.row_identity({**rows["US0003"], "source": "-"}),
                             critic.row_identity(rows["US0003"]))
            for unit, row in rows.items():
                self.assertTrue(critic.independence(row["reviewer"], row["author"],
                                                    row.get("source", ""))[0], unit)
                self.assertEqual(1, critic.rounds_spent(critic.delivery_rounds(root, unit)), unit)


if __name__ == "__main__":
    unittest.main()
