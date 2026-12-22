"""`critic.py record` stores the author's and reviewer's model ids, and `lib/model_family.py` is
the one table that resolves each id's family.

An id the table does not list reads `unknown`, never a guessed family, and a harness with one
model and no tier map (Copilot on grok-4.7) records it without a refusal.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/model_family.py
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loader  # noqa: E402
from test_critic_verdict_provenance import (  # noqa: E402
    _block, _brief, _critic, _env, _project, _session)

from lib import model_family  # noqa: E402

critic = loader.load_script("critic")
SEATS = ("--reviewer", "qa-seat", "--author", "builder (engineering)")


class FamilyTableTests(unittest.TestCase):

    def test_ids_are_recorded_and_the_one_table_resolves_families_with_unknown_for_an_unlisted_id(
            self) -> None:
        """AC4. Mutants: either id dropped; an unmatched id guessed into a family; the dotted
        Copilot form missing its family; a record with neither flag refused."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "proj"
            root.mkdir()
            _project(root, "US0001", "US0002")
            r = _critic(Path(d), "record", "--unit", "US0001", "--verdict", "APPROVE", *SEATS,
                        "--author-model", "claude-opus-5-5", "--reviewer-model", "gpt-5.4",
                        "--root", str(root))
            self.assertEqual(0, r.returncode, r.stdout + r.stderr)
            got = critic.row_models(critic.read_verdicts(root)[-1])
            self.assertEqual(("claude-opus-5-5", "gpt-5.4"),
                             (got["author_model"], got["reviewer_model"]))
            self.assertEqual(("anthropic", "openai"),
                             (got["author_family"], got["reviewer_family"]))
            bare = _critic(Path(d), "record", "--unit", "US0002", "--verdict", "APPROVE", *SEATS,
                           "--root", str(root))
            self.assertEqual(0, bare.returncode, bare.stdout + bare.stderr)
            row = critic.read_verdicts(root)[-1]
            self.assertEqual("-", row["source"])
            self.assertEqual(("unknown", "unknown"), (critic.row_models(row)["author_family"],
                                                      critic.row_models(row)["reviewer_family"]))
        wanted = {"claude-opus-5-5": "anthropic", "claude-sonnet-5.5": "anthropic",
                  "gpt-5.4": "openai", "gemini-3-pro": "google", "acme-coder-2": "unknown",
                  "grok-4.7": "unknown", "": "unknown", None: "unknown"}
        self.assertEqual(wanted, {m: model_family.family(m) for m in wanted})

    def test_an_unlisted_single_model_id_records_unknown_without_refusal(self) -> None:
        """AC5. Mutants: a vendor family guessed for grok-4.7; the record refused for it; the
        line `record` prints silent on the unknown family."""
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            root, cwd, home = base / "proj", base / "elsewhere", base / "home"
            for p in (root, cwd, home):
                p.mkdir()
            _project(root, "US0001")
            path, stem, argv = _brief(cwd, root, "US0001")
            written = _block("US0001", stem)
            path.write_text(written, encoding="utf-8")
            folder = _session(base / "t", root, path, written).flush()
            r = _critic(cwd, *argv, *SEATS, "--reviewer-model", "grok-4.7", "--root", str(root),
                        env=_env(folder, home, harness="copilot"))
            self.assertEqual(0, r.returncode, r.stdout + r.stderr)
            got = critic.row_models(critic.read_verdicts(root)[-1])
            self.assertEqual(("grok-4.7", "unknown", "copilot"),
                             (got["reviewer_model"], got["reviewer_family"], got["harness"]))
            self.assertRegex(r.stdout, r"reviewer model is grok-4\.7 \(unknown\) on copilot")


if __name__ == "__main__":
    unittest.main()
