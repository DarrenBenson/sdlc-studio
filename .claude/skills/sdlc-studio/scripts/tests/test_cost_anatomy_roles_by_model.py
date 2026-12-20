"""US1371: `sprint cost --anatomy` and `sprint report` count a reviewer no verdict names as a
reviewer, show each role's spend on each model, and name tokens no price covers (CR0761).

Every case runs over US1091's fixture harness store (`test_meter_reads_true`): the session's own
transcript and its subagents' `agent-<id>.jsonl` files beside it. The expected figures are formed
here from the fixture's usages and from the shipped price file read as plain JSON, never read back
from the code under test.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/cost_anatomy.py
from __future__ import annotations

import contextlib
import io
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_meter_reads_true as meter  # noqa: E402 - US1091's harness store and workspace

_usage = meter._usage

PRICES = Path(__file__).resolve().parents[2] / "templates" / "model-prices.json"
CHEAP, UNKNOWN = "claude-haiku-4-5", "claude-unpriced-9"
BUILD_B7 = _usage(40, 400, 5_000, 0, 120_000)
REVIEW_Q1 = _usage(6, 60, 4_000, 0, 40_000)
REVIEW_Q2 = _usage(7, 70, 4_100, 0, 41_000)
WORDED_Q3 = _usage(3, 30, 900, 0, 9_000)
HALF_Q4 = _usage(2, 20, 500, 0, 5_000)
#: q3's prompt reads as a reviewer's, and nothing records it as one.
WORDED = ("You are the independent reviewer of US0101. Review the builder's diff as the QA seat "
          "reviewer and return a verdict.")
#: the sections `critic.py brief` assembles, as a brief carries them
BRIEF = ("Review US0101 as the QA seat.\n--- VERIFY COMMAND (run it from the repo root; --dry-run "
         "writes nothing) ---\nverify_ac.py run\nVERDICT: APPROVE or REJECT\nISSUES: ...\n")


def _message(msg_id: str, usage: dict, model: str) -> str:
    return json.dumps({"type": "assistant", "cwd": "/work/repo", "message": {
        "id": msg_id, "model": model, "role": "assistant", "content": [{"type": "text"}],
        "usage": dict(usage)}})


def _prompt(text: str) -> str:
    return json.dumps({"type": "user", "message": {"role": "user", "content": text}})


def _dollars(model: str, *usages: dict) -> float:
    """What the shipped price file charges `model` for `usages`, in dollars."""
    row = next(m for m in json.loads(PRICES.read_text(encoding="utf-8"))["models"]
               if m["model"] == model)
    parts = meter._sum(*usages)
    return sum(parts[c] * row[c] for c in meter.COMPONENTS) / 1_000_000


def _cli(ws, *argv: str) -> str:
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        rc = meter._live("sprint").main(["cost", "--anatomy", *argv, "--root", str(ws.root)])
    assert rc == 0, out.getvalue()
    return out.getvalue()


class CostAnatomyRolesByModelTests(meter._Case):
    def _session(self):
        """An open run. The main thread (opus) and a1 (opus, named by no record); b7, returned as
        US0101's builder, on a cheaper model; q1 spawned as `sdlc-reviewer` and q2 given a
        `critic.py brief`, both on opus and named by no verdict; q3, worded as a reviewer and
        named by nothing, on a model the price file does not list."""
        ws = self.workspace()
        ws.open()
        sub = ws.tx.subagents
        ws.tx._append(sub / "agent-b7.jsonl", [_prompt("Build US0101."),
                                              _message("msg_b7", BUILD_B7, CHEAP)])
        rc, out = ws.lane("return", "--units", "US0101", "--agent", "b7")
        self.assertEqual(0, rc, out)
        ws.tx._append(sub / "agent-q1.jsonl", [_prompt("hello"),
                                              _message("msg_q1", REVIEW_Q1, meter.MODEL)])
        (sub / "agent-q1.meta.json").write_text(json.dumps({"agentType": "sdlc-reviewer"}),
                                                encoding="utf-8")
        ws.tx._append(sub / "agent-q2.jsonl", [_prompt(BRIEF),
                                              _message("msg_q2", REVIEW_Q2, meter.MODEL)])
        ws.tx._append(sub / "agent-q3.jsonl", [_prompt(WORDED),
                                              _message("msg_q3", WORDED_Q3, UNKNOWN)])
        # q4's prompt carries one of the brief's two sections only, which is not a brief
        ws.tx._append(sub / "agent-q4.jsonl", [_prompt("Reply with\nVERDICT: APPROVE or REJECT"),
                                              _message("msg_q4", HALF_Q4, meter.MODEL)])
        return ws

    def _json(self, ws) -> dict:
        return json.loads(_cli(ws, "--format", "json"))

    def test_a_reviewer_no_verdict_names_is_still_counted_as_a_reviewer(self) -> None:
        """AC1. MUTANTS: the meta file's `agentType` not read; the brief's sections not read; a
        prompt that only sounds like a review's counted (q3); one section of the two taken for
        a brief."""
        got = self._json(self._session())
        roles = {r["role"]: r for r in got["roles"]}
        self.assertEqual(2, roles["reviewer"]["agents"])
        self.assertEqual(meter._sum(REVIEW_Q1, REVIEW_Q2),
                         roles["reviewer"]["components"])
        # q3 sounds like a reviewer's and no record names it: still other (with a1)
        self.assertEqual(3, roles["other"]["agents"])
        self.assertEqual(meter._sum(meter.AGENT_A, WORDED_Q3, HALF_Q4),
                         roles["other"]["components"])
        self.assertEqual(1, roles["builder"]["agents"])

    def test_spend_is_shown_by_role_and_by_model(self) -> None:
        """AC2. MUTANTS: the builder's models booked to the whole session's; a role's models
        summed over every role; dollars priced at the first model's rate; a role-model cell's
        tokens counted without cache reads; the report's `roles_models` left out."""
        ws = self._session()
        got = self._json(ws)
        by_role = {r["role"]: {m["model"]: m for m in r["models"]} for r in got["roles"]}
        self.assertEqual({CHEAP}, set(by_role["builder"]))
        self.assertEqual({meter.MODEL}, set(by_role["reviewer"]))
        self.assertEqual({meter.MODEL}, set(by_role["orchestrator"]))
        cell = by_role["builder"][CHEAP]
        self.assertEqual(sum(meter._parts(BUILD_B7).values()), cell["tokens"])
        self.assertEqual(meter._priced(meter._sum(BUILD_B7)), cell["priced"])
        self.assertAlmostEqual(_dollars(CHEAP, BUILD_B7), cell["usd"], 9)
        rev = by_role["reviewer"][meter.MODEL]
        self.assertAlmostEqual(_dollars(meter.MODEL, REVIEW_Q1, REVIEW_Q2), rev["usd"], 9)
        text = _cli(ws)
        self.assertIn(f"  spend of builder on {CHEAP}: {cell['tokens']:,} tokens, "
                      f"{cell['priced']:,} priced, ${cell['usd']:,.2f}", text)
        self.assertIn(f"  spend of reviewer on {meter.MODEL}: {rev['tokens']:,} tokens", text)
        # a model and its long-context id are one row, tokens and dollars summed
        anatomy, rs = meter._live("lib.cost_anatomy"), self.rs
        long_id = "claude-haiku-5-5"
        split = {long_id: meter._sum(BUILD_B7), long_id + "@long-context": meter._sum(REVIEW_Q1)}
        merged = anatomy.model_rows(split, rs.price_table(ws.root)[0])
        self.assertEqual([long_id], [m["model"] for m in merged])
        self.assertEqual(sum(meter._sum(BUILD_B7, REVIEW_Q1).values()), merged[0]["tokens"])
        self.assertEqual(meter._priced(meter._sum(BUILD_B7, REVIEW_Q1)), merged[0]["priced"])
        self.assertIsNotNone(merged[0]["usd"])
        # the report states the same split from the closing reading the close records
        page = self._page(ws)
        figures = next(s for s in page["sections"] if s["key"] == "cost_roles")["figures"]
        said = figures["roles_models"]["value"]
        self.assertIn(f"builder on {CHEAP}: {cell['tokens']:,} tokens, ${cell['usd']:,.2f}", said)
        self.assertIn(f"reviewer on {meter.MODEL}: {rev['tokens']:,} tokens", said)
        # the signed page renders it, in both twins
        sr = meter._live("sprint_report")
        for render in (sr.render_markdown, sr.render_html):
            self.assertIn(f"builder on {CHEAP}: {cell['tokens']:,} tokens, ${cell['usd']:,.2f}",
                          " ".join(render(page).split()), render.__name__)

    def test_tokens_from_an_unpriced_model_are_named_as_unpriced(self) -> None:
        """AC3. MUTANTS: an unpriced model's tokens priced at $0 and summed; the exclusion
        sentence dropped from the total; an unpriced model left out of the rows; the report's
        total left without the sentence."""
        ws = self._session()
        got = self._json(ws)
        other = {m["model"]: m for m in next(r for r in got["roles"]
                                             if r["role"] == "other")["models"]}
        tokens = sum(meter._parts(WORDED_Q3).values())
        self.assertEqual(tokens, other[UNKNOWN]["tokens"])
        self.assertIsNone(other[UNKNOWN]["usd"])
        self.assertIn("not in the price table", other[UNKNOWN]["unpriced"])
        total = got["model_total"]
        self.assertEqual([UNKNOWN], total["unpriced"])
        self.assertEqual(tokens, total["unpriced_tokens"])
        self.assertAlmostEqual(_dollars(meter.MODEL, meter.MAIN_1, meter.AGENT_A, REVIEW_Q1,
                                        REVIEW_Q2, HALF_Q4) + _dollars(CHEAP, BUILD_B7),
                               total["usd"], 9)
        sentence = f"the priced total excludes {tokens:,} tokens of unpriced model(s) " \
                   f"{UNKNOWN} ({tokens:,})"
        self.assertEqual(sentence, total["excludes"])
        text = _cli(ws)
        self.assertIn(f"  spend of other on {UNKNOWN}: {tokens:,} tokens, "
                      f"{meter._priced(meter._sum(WORDED_Q3)):,} priced, unpriced (", text)
        self.assertIn(f"; {sentence}", text)
        figures = next(s for s in self._page(ws)["sections"]
                       if s["key"] == "cost_roles")["figures"]
        self.assertIn(sentence, figures["roles_total"]["value"])
        self.assertIn(f"other on {UNKNOWN}: {tokens:,} tokens, unpriced (",
                      figures["roles_models"]["value"])

    def _page(self, ws) -> dict:
        """The report page over a closing reading recorded as the close records it."""
        anatomy = meter._live("lib.cost_anatomy")
        self.assertIsNotNone(self.rs.stamp_tokens(ws.root, "close"))
        reading = anatomy.closing_reading(ws.root)
        self.assertIsNotNone(self.rs.stamp_cost_roles(ws.root, roles=reading))
        return ws.page()


class RoleDollarsTests(meter._Case):
    """BG2071: a role's cost is dollars from priced models only; the docs say dollars."""
    _session = CostAnatomyRolesByModelTests._session
    _json = CostAnatomyRolesByModelTests._json

    def test_an_unpriced_role_is_none_not_zero(self) -> None:
        """AC2. MUTANT: a None usd summed as $0 (a role whose only model is unpriced reads 0)."""
        anatomy = meter._live("lib.cost_anatomy")
        gone = {"model": UNKNOWN, "tokens": 5, "priced": 5, "usd": None,
                "unpriced": "not in the price table"}
        self.assertIsNone(anatomy._role_usd([gone]))
        self.assertEqual(2.5, anatomy._role_usd([gone, {**gone, "model": CHEAP, "usd": 2.5}]))
        got = self._json(self._session())
        other = next(r for r in got["roles"] if r["role"] == "other")
        self.assertIn(UNKNOWN, [m["model"] for m in other["models"] if m["usd"] is None])
        self.assertAlmostEqual(_dollars(meter.MODEL, meter.AGENT_A, HALF_Q4), other["usd"], 9)
        self.assertEqual([UNKNOWN], got["model_total"]["unpriced"])

    def test_role_table_has_a_dollars_column(self) -> None:
        """AC3. MUTANT: the dollars column dropped, or a role's dollars printed from another row."""
        ws = self._session()
        got = self._json(ws)
        text = _cli(ws)
        header = next(ln for ln in text.splitlines() if ln.startswith("role "))
        self.assertEqual(["role", "dollars", "agents"], header.split()[:3])
        for row in got["roles"]:
            line = next(ln for ln in text.splitlines() if ln.startswith(f"{row['role']} "))
            # first word of "not available"; a role leaving out an unpriced model is marked +
            want = "not" if row["usd"] is None else f"${row['usd']:,.2f}" + (
                "+" if any(m["usd"] is None for m in row["models"]) else "")
            self.assertEqual(want, line.split()[1], row["role"])
        builder = next(r for r in got["roles"] if r["role"] == "builder")
        self.assertAlmostEqual(_dollars(CHEAP, BUILD_B7), builder["usd"], 9)

    def test_docs_state_the_cost_in_dollars(self) -> None:
        """AC4. MUTANT: either page calling the cost a 'priced cost' again."""
        root = Path(__file__).resolve().parents[2]
        retro = " ".join((root / "reference-retro.md").read_text(encoding="utf-8").split())
        tmpl = " ".join((root / "templates/core/sprint-report.md").read_text(
            encoding="utf-8").split())
        self.assertIn("run's cost in dollars below its unit table", retro)
        self.assertNotIn("run's priced cost below", retro)
        # every other use of the phrase is the legacy `**Priced cost:` opener, capitalised
        self.assertNotIn("priced cost", retro)
        self.assertIn("the window's priced tokens from the harness", retro)
        # the template's older-page sentence is signed-page text and stays as it was
        self.assertIn("share of the role's priced cost; context is", tmpl)
        self.assertEqual(1, tmpl.count("share of the role's priced cost"))

    def test_an_anatomy_built_over_only_unpriced_models_has_no_dollars(self) -> None:
        """AC2. MUTANT: `_finish` writing `_role_usd(models) or 0` into a built row."""
        ws = self.workspace()
        ws.open()
        sub = ws.tx.subagents
        ws.tx._append(sub / "agent-b7.jsonl", [_prompt("Build US0101."),
                                              _message("msg_b7", BUILD_B7, UNKNOWN)])
        rc, out = ws.lane("return", "--units", "US0101", "--agent", "b7")
        self.assertEqual(0, rc, out)
        got = self._json(ws)
        builder = next(r for r in got["roles"] if r["role"] == "builder")
        self.assertEqual([UNKNOWN], [m["model"] for m in builder["models"]])
        self.assertIsNone(builder["usd"])
        text = _cli(ws)
        line = next(ln for ln in text.splitlines() if ln.startswith("builder "))
        self.assertEqual("not available", " ".join(line.split()[1:3]))
        self.assertNotIn("$0.00", line)
        self.assertIn("a model it does not price is left out, never $0", " ".join(text.split()))


if __name__ == "__main__":
    unittest.main()
