"""With `review.reviewer_family: different`, `critic.py brief` names the harness and model to
dispatch the reviewer to (a family other than the builder's, in the form `sprint lane run
--harness` takes), or says why none can be named; with the setting off the brief is unchanged.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/lanes.py
from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loader  # noqa: E402
from test_critic_verdict_provenance import _critic, _project, _write  # noqa: E402

from lib import lanes  # noqa: E402

critic = loader.load_script("critic")
LINE = re.compile(r"--harness (\S+) --model ([^\s`:]+)")
NONE = "no reviewer of a different family can be named"


def _tree(d: str, review: str = "", models: str = "", builder: tuple | None = None) -> Path:
    """A project with one unit, its config, and the builder's lane run record, if any."""
    root = Path(d) / "proj"
    root.mkdir()
    _project(root, "US0001")
    cfg = (f"review:\n{review}" if review else "") + (f"routing:\n  models:\n{models}"
                                                     if models else "")
    if cfg:
        _write(root, "sdlc-studio/.config.yaml", cfg)
    if builder:
        _write(root, f"{lanes.RUN_RECORDS}/US0001/s1.json", json.dumps(
            {"unit": "US0001", "harness": builder[0], "model": None, "usage_model": builder[1],
             "started_at": "2026-12-22T01:00:00Z"}))
    return root


def _brief(root: Path):
    return _critic(root.parent, "brief", "--unit", "US0001", "--seat", "qa", "--root", str(root))


class ReviewerFamilyDispatchTests(unittest.TestCase):

    def test_the_brief_names_a_harness_and_model_of_another_family(self) -> None:
        """AC1. Mutants: the builder's own family named; a harness `BINARIES` lacks; the line
        absent; the reference silent on it. Control: the model named is one routing.models
        declares."""
        with tempfile.TemporaryDirectory() as d:
            root = _tree(d, "  reviewer_family: different\n",
                         "    xlarge: claude-sonnet-5.5\n    large: gpt-5.4\n",
                         ("claude", "claude-opus-5-5"))
            r = _brief(root)
            self.assertEqual(0, r.returncode, r.stderr)
            found = LINE.search(r.stdout)
            self.assertTrue(found, r.stdout[:2000])
            harness, model = found.groups()
            self.assertIn(harness, lanes.BINARIES)
            self.assertEqual(("codex", "gpt-5.4"), (harness, model))
            block = r.stdout.split("REVIEWER DISPATCH")[1].split("---")[1]
            self.assertIn("give this brief to a fresh session of", block)
            self.assertIn("`sprint lane run` builds and does not review", block)
            self.assertEqual("openai", critic.model_family.family(model))
            self.assertNotIn("claude-sonnet-5.5", r.stdout.split("REVIEWER DISPATCH")[1][:400])
        ref = (Path(loader.__file__).resolve().parents[2] / "reference-review.md").read_text(
            encoding="utf-8")
        self.assertRegex(ref, r"REVIEWER DISPATCH[^\n]*--harness H --model M[^\n]*does not review")

    def test_no_dispatch_line_when_the_setting_is_any(self) -> None:
        """AC2. Mutants: a dispatch line under `any` or with the key unset; a changed brief
        text or fingerprint where the setting is off."""
        with tempfile.TemporaryDirectory() as d:
            root = _tree(d, "", "    large: gpt-5.4\n", ("claude", "claude-opus-5-5"))
            outs = []
            for review in ("", "review:\n  reviewer_family: any\n"):
                _write(root, "sdlc-studio/.config.yaml",
                       review + "routing:\n  models:\n    large: gpt-5.4\n")
                r = _brief(root)
                self.assertEqual(0, r.returncode, r.stderr)
                self.assertNotIn("REVIEWER DISPATCH", r.stdout)
                self.assertIsNone(LINE.search(r.stdout))
                # the fingerprint (before the dash) is the brief's; the suffix is per issue
                outs.append(re.sub(r"-[0-9a-f]{8}\b", "", r.stdout))
            self.assertEqual(outs[0], outs[1])

    def test_an_unknown_builder_family_names_no_dispatch(self) -> None:
        """AC3. Mutants: a harness and model named on a guess; the line silent on why."""
        with tempfile.TemporaryDirectory() as d:
            root = _tree(d, "  reviewer_family: different\n", "    large: gpt-5.4\n")
            r = _brief(root)
            self.assertEqual(0, r.returncode, r.stderr)
            self.assertIn(NONE, r.stdout)
            self.assertIn("not recorded", r.stdout)
            self.assertIsNone(LINE.search(r.stdout))

    def test_a_single_model_harness_names_no_dispatch_and_falls_back_to_nothing(self) -> None:
        """AC4. Mutants: a vendor model named as a fallback; the brief refused; the line not
        saying the harness offers one model."""
        with tempfile.TemporaryDirectory() as d:
            root = _tree(d, "  reviewer_family: different\n", "", ("copilot", "grok-4.7"))
            r = _brief(root)
            self.assertEqual(0, r.returncode, r.stderr)
            block = r.stdout.split("REVIEWER DISPATCH")[1].split("---")[1]
            self.assertIn(NONE, block)
            self.assertIn("the project declares no other model (routing.models is empty)", block)
            self.assertNotIn("offers one model", block)
            self.assertIsNone(LINE.search(r.stdout))
            for vendor in ("claude", "gpt-", "gemini"):
                self.assertNotIn(vendor, block)

    def _runs(self, root: Path, *runs: tuple) -> None:
        for n, (name, harness, model, staged, at) in enumerate(runs):
            _write(root, f"{lanes.RUN_RECORDS}/US0001/{name}.json", json.dumps(
                {"unit": "US0001", "harness": harness, "model": None, "usage_model": model,
                 "started_at": at, "staged": staged}))

    def _named(self, d: str, models: str, *runs: tuple, builder: tuple | None = None) -> str:
        root = _tree(d, "  reviewer_family: different\n", models, builder)
        self._runs(root, *runs)
        r = _brief(root)
        self.assertEqual(0, r.returncode, r.stderr)
        return r.stdout.split("REVIEWER DISPATCH")[1].split("---")[1]

    def test_the_builder_is_the_latest_run_that_staged_work(self) -> None:
        """US1241 repair. Mutants: a later run that staged nothing read as the builder; the
        earliest run read instead of the latest that staged."""
        models = "    xlarge: claude-sonnet-5.5\n    large: gpt-5.4\n"
        with tempfile.TemporaryDirectory() as d:
            block = self._named(d, models,
                                ("a", "claude", "claude-opus-5-5", ["x.py"], "2026-12-22T01:00:00Z"),
                                ("b", "codex", "gpt-5.4", [], "2026-12-22T02:00:00Z"))
            self.assertIn("--harness codex --model gpt-5.4", block)
        with tempfile.TemporaryDirectory() as d:
            block = self._named(d, models,
                                ("a", "codex", "gpt-5.4", ["x.py"], "2026-12-22T01:00:00Z"),
                                ("b", "claude", "claude-opus-5-5", ["x.py"], "2026-12-22T02:00:00Z"))
            self.assertIn("--harness codex --model gpt-5.4", block)
            self.assertNotIn("--model claude", block)

    def test_the_last_recorded_author_model_stands_where_no_lane_ran(self) -> None:
        """US1241 repair. Mutant: the author-model fallback dropped."""
        with tempfile.TemporaryDirectory() as d:
            root = _tree(d, "  reviewer_family: different\n", "    large: gpt-5.4\n")
            rec = _critic(root.parent, "record", "--unit", "US0001", "--verdict", "REJECT",
                          "--reviewer", "qa-seat", "--author", "builder (engineering)",
                          "--issues", "[new] x", "--author-model", "claude-opus-5-5",
                          "--reviewer-model", "gpt-5.4", "--root", str(root))
            self.assertEqual(0, rec.returncode, rec.stdout + rec.stderr)
            r = _brief(root)
            self.assertIn("--harness codex --model gpt-5.4",
                          r.stdout.split("REVIEWER DISPATCH")[1].split("---")[1])

    def test_a_run_that_staged_nothing_leaves_the_recorded_author_model_to_stand(self) -> None:
        """BG2131. Mutant: a run holding `staged: []` read as the builder. The only run is a
        codex one that staged nothing, and the verdict row records a claude author."""
        models = "    xlarge: claude-sonnet-5.5\n    large: gpt-5.4\n"
        run = ("a", "codex", "gpt-5.4", [], "2026-12-22T01:00:00Z")
        with tempfile.TemporaryDirectory() as d:
            root = _tree(d, "  reviewer_family: different\n", models)
            self._runs(root, run)
            rec = _critic(root.parent, "record", "--unit", "US0001", "--verdict", "REJECT",
                          "--reviewer", "qa-seat", "--author", "builder (engineering)",
                          "--issues", "[new] x", "--author-model", "claude-opus-5-5",
                          "--reviewer-model", "gpt-5.4", "--root", str(root))
            self.assertEqual(0, rec.returncode, rec.stdout + rec.stderr)
            block = _brief(root).stdout.split("REVIEWER DISPATCH")[1].split("---")[1]
            self.assertIn("--harness codex --model gpt-5.4", block)
            self.assertNotIn("--harness claude", block)
        # with no author model recorded either, the brief says so
        with tempfile.TemporaryDirectory() as d:
            block = self._named(d, models, run)
            self.assertIn("the builder's model is not recorded", block)
            self.assertIsNone(LINE.search(block))
        # control: the same run holding staged work is the builder, so claude is named
        with tempfile.TemporaryDirectory() as d:
            block = self._named(d, models, ("a", "codex", "gpt-5.4", ["x.py"],
                                            "2026-12-22T01:00:00Z"))
            self.assertIn("--harness claude --model claude-sonnet-5.5", block)

    def test_an_unlisted_builder_with_a_tier_map_and_unharnessed_families_name_nothing(self) -> None:
        """US1241 repair. Mutants: the unlisted-builder branch removed (a model named on a
        guess); a family with no harness (google) mapped to one; the smaller tier named first."""
        with tempfile.TemporaryDirectory() as d:
            block = self._named(d, "    large: gpt-5.4\n",
                                ("a", "copilot", "grok-4.7", ["x.py"], "2026-12-22T01:00:00Z"))
            self.assertIn("not in the family table", block)
            self.assertIsNone(LINE.search(block))
        with tempfile.TemporaryDirectory() as d:
            block = self._named(d, "    large: gemini-3-pro\n",
                                ("a", "claude", "claude-opus-5-5", ["x.py"], "2026-12-22T01:00:00Z"))
            self.assertIn(NONE, block)
            self.assertIsNone(LINE.search(block))
        with tempfile.TemporaryDirectory() as d:
            block = self._named(d, "    small: gemini-3-pro\n    medium: gpt-5.3\n    xlarge: gpt-5.4\n",
                                ("a", "claude", "claude-opus-5-5", ["x.py"], "2026-12-22T01:00:00Z"))
            self.assertIn("--model gpt-5.4", block)


if __name__ == "__main__":
    unittest.main()
