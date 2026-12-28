"""US1124: `sprint.py cost --anatomy` breaks a session's spend down by role and names the tool
outputs that drove it (CR0666).

Every case runs over US1091's fixture harness store (`test_meter_reads_true`): the session's own
transcript and its subagents' `agent-<id>.jsonl` files beside it. Roles come from the run's own
records, written by the shipped writers: `sprint lane return --agent` for a builder and its
repair, and `critic.record_verdict` (the writer `sprint lane accept` drives through `critic.py
record`) for each reviewer. The expected figures are formed here from the fixture's usages and
the fixture's own weight table, never read back from the code under test.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/cost_anatomy.py
from __future__ import annotations

import contextlib
import io
import itertools
import json
import random
import re
import sys
import time
import unittest
import unittest.mock
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_meter_reads_true as meter  # noqa: E402 - US1091's harness store and workspace
import test_session_meter_identity as sessions  # noqa: E402 - a run's sessions under a fixture HOME

_usage = meter._usage

MAIN_2 = _usage(30, 300, 0, 2_000, 80_000)
MAIN_2_EARLY_OUTPUT = 120
MAIN_3 = _usage(12, 120, 0, 3_000, 90_000)
MAIN_4 = _usage(8, 80, 0, 500, 95_000)
BUILD_X = _usage(40, 400, 5_000, 0, 120_000)
BUILD_X_EARLY_OUTPUT = 90
BUILD_Y = _usage(15, 150, 800, 0, 30_000)
REVIEW_Q3 = _usage(6, 60, 4_000, 0, 40_000)
REVIEW_Q4 = _usage(7, 70, 4_100, 0, 41_000)
REPAIR_Z = _usage(25, 250, 2_500, 0, 60_000)
STRAY_Q0 = _usage(3, 30, 900, 0, 9_000)
#: messages read on two transcripts: msg_shared partial on the main thread and whole on agent-x1,
#: msg_shared_2 whole on the main thread and partial on agent-x1
SHARED = _usage(9, 900, 0, 1_500, 20_000)
SHARED_PARTIAL_OUTPUT = 10
OWN_X1 = _usage(4, 40, 700, 0, 8_000)
#: an agent whose first call is small and whose later call is its largest (US1132 AC4)
H5_START = _usage(5, 50, 20_000, 0, 0)
H5_LATER = _usage(5, 50, 1_000, 0, 140_000)
#: a start of 10,005 and one of 125,005, either side of a 100,000 budget (US1132 round 1)
LEAN_START = _usage(5, 50, 0, 0, 10_000)
HEAVY_START = _usage(5, 50, 0, 0, 125_000)

#: q0's prompt reads as a reviewer's, and no record names q0.
REVIEWER_WORDED_PROMPT = ("You are the independent reviewer of US0101. Review the builder's "
                          "diff as the QA seat reviewer and return a verdict.")


def _ctx(usage: dict) -> int:
    p = meter._parts(usage)
    return p["input"] + p["cache_write_5m"] + p["cache_write_1h"] + p["cache_read"]


def _stamp(at: datetime | None) -> dict:
    """A record's `timestamp`, as the harness writes it, or none."""
    return {} if at is None else {"timestamp": at.isoformat(timespec="milliseconds").replace(
        "+00:00", "Z")}


def _assistant(msg_id: str | None, usage: dict, blocks: list[dict],
               at: datetime | None = None) -> str:
    msg = {"model": meter.MODEL, "role": "assistant", "content": blocks, "usage": dict(usage)}
    if msg_id is not None:
        msg["id"] = msg_id
    return json.dumps({"type": "assistant", "cwd": "/work/repo", "message": msg} | _stamp(at))


def _tool_use(tid: str, name: str, **inp) -> dict:
    return {"type": "tool_use", "id": tid, "name": name, "input": inp}


def _result(tid: str, size: int, as_list: bool = False, at: datetime | None = None) -> str:
    content = [{"type": "text", "text": "x" * size}] if as_list else "y" * size
    return json.dumps({"type": "user", "message": {"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": tid, "content": content}]}} | _stamp(at))


def _prompt(text: str) -> str:
    return json.dumps({"type": "user", "message": {"role": "user", "content": text}})


def _cli_apart(ws, *argv: str) -> tuple[int, str, str]:
    """The command's exit, stdout and stderr, kept apart: the JSON form is read from stdout
    alone, so a warning on stderr can neither break the parse nor hide inside it."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = meter._live("sprint").main(["cost", "--anatomy", *argv, "--root", str(ws.root)])
    return rc, out.getvalue(), err.getvalue()


def _cli(ws, *argv: str) -> tuple[int, str]:
    rc, out, err = _cli_apart(ws, *argv)
    return rc, out + err


class CostAnatomyTests(meter._Case):
    def _session(self):
        """An open run over the fixture session. Main thread: four calls, the second logged on
        two lines (the first with a smaller output count), and two tool outputs. US0101 built by
        b7 (eleven small Grep outputs between its two calls, its first call logged partial then
        whole), REJECTed by agent-q3, repaired by r9 (whose 200,000-character output no later
        call re-reads), then APPROVEd by agent-q3; q4, recorded bare, APPROVEs US0102. a1 and
        q0 are named by no record."""
        ws = self.workspace()
        ws.open()
        tx = ws.tx
        tx._append(tx.main, [
            _assistant("msg_main_2", dict(MAIN_2, output_tokens=MAIN_2_EARLY_OUTPUT),
                       [{"type": "thinking"}]),
            _assistant("msg_main_2", MAIN_2, [_tool_use("t_log", "Bash", command="git log -p")]),
            _result("t_log", 40_000),
            _assistant("msg_main_3", MAIN_3, [_tool_use("t_big", "Read",
                                                        file_path="src/huge.py")]),
            _result("t_big", 70_000, as_list=True),
            _assistant("msg_main_4", MAIN_4, [{"type": "text"}])])
        b7 = tx.subagents / "agent-b7.jsonl"
        grep = [line for n in range(1, 12) for line in (
            _assistant("msg_b7_x", BUILD_X, [_tool_use(f"g{n}", "Grep", pattern=f"p{n}")]),
            _result(f"g{n}", 100 * n))]
        tx._append(b7, [_prompt("Build US0101."),
                        _assistant("msg_b7_x", dict(BUILD_X, output_tokens=BUILD_X_EARLY_OUTPUT),
                                   [{"type": "thinking"}]),
                        *grep, _assistant("msg_b7_y", BUILD_Y, [{"type": "text"}])])
        rc, out = ws.lane("return", "--units", "US0101", "--agent", "b7")
        self.assertEqual(0, rc, out)
        critic = meter._live("critic")
        tx._append(tx.subagents / "agent-q3.jsonl",
                   [_assistant("msg_q3", REVIEW_Q3, [{"type": "text"}])])
        critic.record_verdict(ws.root, "US0101", "REJECT", reviewer="agent-q3",
                              author="agent-b7", issues="BLOCKING: [new] the criterion is red")
        tx._append(tx.subagents / "agent-r9.jsonl", [
            _assistant("msg_r9", REPAIR_Z, [_tool_use("t_dump", "Bash", command="cat dump")]),
            _result("t_dump", 200_000)])
        rc, out = ws.lane("return", "--units", "US0101", "--agent", "r9")
        self.assertEqual(0, rc, out)
        tx._append(tx.subagents / "agent-q4.jsonl",
                   [_assistant("msg_q4", REVIEW_Q4, [{"type": "text"}])])
        # round 2 is re-checked by the round-1 reviewer (critic's round rule); q4, recorded by its
        # bare id, reviews US0102
        critic.record_verdict(ws.root, "US0101", "APPROVE", reviewer="agent-q3", author="agent-r9")
        critic.record_verdict(ws.root, "US0102", "APPROVE", reviewer="q4", author="agent-zz")
        tx._append(tx.subagents / "agent-q0.jsonl",
                   [_prompt(REVIEWER_WORDED_PROMPT),
                    _assistant("msg_q0", STRAY_Q0, [{"type": "text"}])])
        return ws

    def _json(self, ws) -> dict:
        rc, out, err = _cli_apart(ws, "--format", "json")
        self.assertEqual(0, rc, out + err)
        return json.loads(out)

    def test_a_hand_spawned_lane_agent_is_counted_under_the_role_its_brief_gave_it(self) -> None:
        """BG2076. A subagent no delegated record names, whose first prompt is a lane brief, is a
        builder; one whose prompt carries the repair section is a repair. Neither is `other`."""
        ws = self._session()
        brief = ("Obligations on this lane:\n  - x\n  Hand in, under sdlc-studio/.local/lane/ "
                 "at the project root:")
        tx = ws.tx
        tx._append(tx.subagents / "agent-h1.jsonl",
                   [_prompt(brief), _assistant("msg_h1", REVIEW_Q4, [{"type": "text"}])])
        tx._append(tx.subagents / "agent-h2.jsonl",
                   [_prompt(brief + "\n--- REPAIR: what this repair of US0101 answers ---"),
                    _assistant("msg_h2", REVIEW_Q3, [{"type": "text"}])])
        by_role = {r["role"]: r for r in self._json(ws)["roles"]}
        self.assertEqual(2, by_role["builder"]["agents"])
        self.assertEqual(2, by_role["repair"]["agents"])
        self.assertEqual(2, by_role["other"]["agents"])

    def test_per_role_rows_from_lane_records(self) -> None:
        """AC1. MUTANTS: a message counted at its first, partial usage record (main's msg_main_2
        at output 120, b7's msg_b7_x at 90); a message counted once per record (msg_b7_x has
        twelve); the repair booked as a builder (agents of a unit not split by its first
        verdict's author); a role's first context taken from its last call, or from its first
        agent alone rather than each agent's first call (reviewer, other); the average taken over
        the role's agents rather than its calls; a share formed over one role alone; a message
        read on two transcripts counted at its first transcript's partial usage (msg_shared at
        output 10 on the main thread, 900 on agent-x1), or at its later copy rather than its
        largest (msg_shared_2, whole first), or counted on both, or booked to the last
        transcript reading it rather than the side the meter books it to. Each moves a
        figure asserted."""
        ws = self._session()
        by_agent = {  # each role's agents, each agent's calls in order
            "orchestrator": ((meter.MAIN_1, MAIN_2, MAIN_3, MAIN_4),),
            "builder": ((BUILD_X, BUILD_Y),),
            "reviewer": ((REVIEW_Q3,), (REVIEW_Q4,)),
            "repair": ((REPAIR_Z,),),
            "other": ((meter.AGENT_A,), (STRAY_Q0,)),
        }
        roles = {r: tuple(u for calls in a for u in calls) for r, a in by_agent.items()}
        agents = {r: len(a) for r, a in by_agent.items()}
        firsts = {r: sum(_ctx(calls[0]) for calls in a) / len(a) for r, a in by_agent.items()}
        priced = {r: meter._priced(meter._sum(*us)) for r, us in roles.items()}
        total = meter._priced(meter._sum(*(u for us in roles.values() for u in us)))
        got = self._json(ws)
        self.assertEqual(list(roles), [row["role"] for row in got["roles"]])
        for row in got["roles"]:
            us, role = roles[row["role"]], row["role"]
            parts = meter._sum(*us)
            self.assertEqual(agents[role], row["agents"], role)
            self.assertEqual(len(us), row["calls"], role)
            self.assertEqual(priced[role], row["priced"], role)
            self.assertAlmostEqual(priced[role] / sum(priced.values()), row["share"], 9, role)
            self.assertEqual(parts, row["components"], role)
            weighed = {c: parts[c] * meter.WEIGHTS[c] for c in meter.COMPONENTS}
            whole = sum(weighed.values())
            self.assertAlmostEqual(weighed["cache_read"] / whole, row["split"]["cache_read"], 9)
            self.assertAlmostEqual((weighed["cache_write_5m"] + weighed["cache_write_1h"]) / whole,
                                   row["split"]["cache_write"], 9)
            self.assertAlmostEqual(weighed["output"] / whole, row["split"]["output"], 9)
            self.assertAlmostEqual(firsts[role], row["first_context"], 6, role)
            self.assertAlmostEqual(sum(_ctx(u) for u in us) / len(us), row["avg_context"], 6)
        self.assertEqual(total, got["total"]["priced"])
        # the anatomy's whole is the meter's own reading of the same session
        self.assertEqual(meter._live("lib.run_state").claude_tokens(ws.root)["priced"], total)
        rc, text = _cli(ws)
        self.assertEqual(0, rc, text)
        builder = next(line for line in text.splitlines() if line.startswith("builder "))
        self.assertIn(f"{priced['builder']:,}", builder)
        self.assertIn(f"{100 * priced['builder'] / sum(priced.values()):.1f}%", builder)
        self.assertIn(f"{_ctx(BUILD_X):,}", builder)
        # a message read on two transcripts counts once at its largest usage across both, booked
        # to the side that read it first, as the meter reads it
        ws = self.workspace(agents=False)
        partial = dict(SHARED, output_tokens=SHARED_PARTIAL_OUTPUT)
        ws.tx._append(ws.tx.main, [_assistant("msg_shared", partial, [{"type": "text"}]),
                                   _assistant("msg_shared_2", SHARED, [{"type": "text"}])])
        ws.tx._append(ws.tx.subagents / "agent-x1.jsonl", [
            _assistant("msg_shared", SHARED, [{"type": "text"}]),
            _assistant("msg_shared_2", partial, [{"type": "text"}]),
            _assistant("msg_x1", OWN_X1, [{"type": "text"}])])
        doc = self._json(ws)
        got = {row["role"]: row for row in doc["roles"]}
        run_state = meter._live("lib.run_state")
        reading = run_state.claude_tokens(ws.root)
        self.assertEqual(meter._priced(meter._sum(meter.MAIN_1, SHARED, SHARED, OWN_X1)),
                         doc["total"]["priced"])
        self.assertEqual(reading["priced"], doc["total"]["priced"])
        self.assertEqual(meter._priced(meter._sum(meter.MAIN_1, SHARED, SHARED)),
                         got["orchestrator"]["priced"])
        self.assertEqual(run_state.price(reading["main"]), got["orchestrator"]["priced"])
        self.assertEqual(meter._priced(meter._sum(OWN_X1)), got["other"]["priced"])
        self.assertEqual((3, 1), (got["orchestrator"]["calls"], got["other"]["calls"]))

    def test_the_heaviest_tool_outputs_are_named(self) -> None:
        """AC2. MUTANTS: outputs ranked by size alone (r9's 200,000-character dump, which no later
        call re-reads, and t_big ahead of t_log); the later calls counted over the whole session
        rather than the output's own transcript; a call counted once per record (msg_b7_x's
        twelve records); a list-shaped result sized as zero; more or fewer than ten named; the
        producer not named. Each moves the list asserted."""
        ws = self._session()
        got = self._json(ws)["outputs"]
        expected = [("Bash: git log -p", 40_000, 2), ("Read: src/huge.py", 70_000, 1)] + [
            (f"Grep: p{n}", 100 * n, 1) for n in range(11, 3, -1)]
        self.assertEqual(expected, [(o["producer"], o["size"], o["later_calls"]) for o in got])
        self.assertEqual([s * k for _p, s, k in expected], [o["cost"] for o in got])
        self.assertEqual(["orchestrator", "orchestrator"] + ["builder"] * 8,
                         [o["role"] for o in got])
        rc, text = _cli(ws)
        self.assertEqual(0, rc, text)
        tail = text.split("Heaviest tool outputs", 1)[1]
        self.assertIn("80,000", tail.splitlines()[1])
        self.assertIn("Bash: git log -p", tail.splitlines()[1])
        self.assertNotIn("cat dump", tail)

    def test_an_unrecorded_agent_is_other(self) -> None:
        """AC3. MUTANTS: a role guessed from prompt wording (q0's prompt names it the reviewer);
        an agent the records do not name dropped from the reading rather than counted under
        other; a reviewer matched only with its `agent-` prefix (q4 is recorded bare). Each moves
        the roles or the agents asserted."""
        ws = self._session()
        anatomy = meter._live("lib.cost_anatomy")
        roles = anatomy.agent_roles(ws.state(), meter._live("critic").read_verdicts(ws.root))
        self.assertEqual({"b7": "builder", "r9": "repair", "q3": "reviewer", "q4": "reviewer"},
                         roles)
        got = {row["role"]: row for row in self._json(ws)["roles"]}
        self.assertEqual(2, got["other"]["agents"])
        self.assertEqual(["agent-a1", "agent-q0"], got["other"]["agent_ids"])
        self.assertEqual(["agent-q3", "agent-q4"], got["reviewer"]["agent_ids"])
        self.assertEqual(meter._priced(meter._sum(meter.AGENT_A, STRAY_Q0)),
                         got["other"]["priced"])

    def test_agent_key_reads_the_id_before_a_seat_suffix(self) -> None:
        """BG1764 AC1. MUTANTS: the seat suffix not stripped (every seat-suffixed form reads
        None); a suffix stripped with no space before it, or one that is not trailing, or one
        holding more than a role and `seat`, or one naming no shipped seat (`(lock-in)`); a seat
        name alone read as an id, in any case, or judged only before the suffix is stripped. Each
        moves a value asserted."""
        key = meter._live("lib.cost_anatomy").agent_key
        aid = "a99db4ff5609aac1b"
        for name in (aid, f"agent-{aid}", f"agent-{aid} (qa)", f"{aid} (engineering)",
                     f"agent-{aid} (product)", f"  agent-{aid}  (QA)  ", f"agent-{aid} (qa seat)",
                     f"agent-{aid} ( qa )"):
            self.assertEqual(aid, key(name), name)
        for name in ("qa", "engineering", "product", "QA", " qa ", "(qa)", "qa (qa)",
                     "build lane", "Sam Eriksson (qa)", f"agent-{aid}(qa)",
                     f"agent-{aid} (qa) r2", f"agent-{aid} (qa seat, delivery)",
                     f"agent-{aid} (qa) (qa)", "agent- (qa)", f"agent-{aid} (lock-in)",
                     "self-review (lock-in)", "sdlc-studio (agent)", "", None):
            self.assertIsNone(key(name), name)

    def test_a_reviewer_recorded_with_its_seat_is_a_reviewer(self) -> None:
        """BG1764 AC1. MUTANTS: the seat suffix not stripped, so q0, recorded as `agent-q0 (qa)`,
        stays under other and the reviewer row counts two agents. Each moves the roles or the
        rows asserted."""
        ws = self._session()
        critic = meter._live("critic")
        critic.record_verdict(ws.root, "US0103", "APPROVE", reviewer="agent-q0 (qa)",
                              author="agent-zz")
        anatomy = meter._live("lib.cost_anatomy")
        roles = anatomy.agent_roles(ws.state(), critic.read_verdicts(ws.root))
        self.assertEqual("reviewer", roles.get("q0"), roles)
        got = {row["role"]: row for row in self._json(ws)["roles"]}
        self.assertEqual(["agent-q0", "agent-q3", "agent-q4"], got["reviewer"]["agent_ids"])
        self.assertEqual(3, got["reviewer"]["agents"])
        self.assertEqual(["agent-a1"], got["other"]["agent_ids"])

    def test_a_project_declared_seat_is_read_as_a_seat(self) -> None:
        """BG1764 AC1, a seat the project declares with its own card. MUTANTS: the seats read as
        the shipped three only, in `project_seats` or in `anatomy`; the declared roles of
        `personas/amigos` left out; `agent_roles` reading the author or the reviewer cell
        against the shipped seats. Each moves a key, a role or a row asserted."""
        ws = self._session()
        for sub, role in (("seats", "security"), ("amigos", "legal")):
            card = ws.root / "sdlc-studio" / "personas" / sub / f"{role}.md"
            card.parent.mkdir(parents=True, exist_ok=True)
            card.write_text(f"# Pat Doe - {role}\n\n<!-- role: {role} -->\n", encoding="utf-8")
        critic = meter._live("critic")
        warned = io.StringIO()
        with contextlib.redirect_stderr(warned):
            critic.record_verdict(ws.root, "US0103", "APPROVE", reviewer="agent-q0 (security)",
                                  author="agent-zz")
        self.assertIn("author 'agent-zz' lacks the `<holder> (<role>)` form", warned.getvalue())
        got = {row["role"]: row for row in self._json(ws)["roles"]}
        self.assertEqual(["agent-q0", "agent-q3", "agent-q4"], got["reviewer"]["agent_ids"])
        self.assertEqual(["agent-a1"], got["other"]["agent_ids"])
        anatomy = meter._live("lib.cost_anatomy")
        seats = anatomy.project_seats(ws.root)
        aid = "a99db4ff5609aac1b"
        for name in (f"agent-{aid} (security)", f"agent-{aid} (Security seat)",
                     f"agent-{aid} (legal)", f"agent-{aid} (qa)", f"{aid} (engineering)"):
            self.assertEqual(aid, anatomy.agent_key(name, seats), name)
        for name in ("security", "Security", "legal", "qa", "self-review (lock-in)",
                     "build lane", "Pat Doe (security)"):
            self.assertIsNone(anatomy.agent_key(name, seats), name)
        self.assertIsNone(anatomy.agent_key(f"agent-{aid} (security)"))
        state = {meter._live("lib.run_state").DELEGATED: [
            {"unit": "US0101", "agent": "b7", "tokens": 10},
            {"unit": "US0101", "agent": "r9", "tokens": 10}]}
        verdicts = [{"unit": "US0101", "author": "agent-r9 (security)",
                     "reviewer": "agent-q0 (security)"}]
        self.assertEqual({"b7": "repair", "r9": "builder", "q0": "reviewer"},
                         anatomy.agent_roles(state, verdicts, seats))
        self.assertEqual({"b7": "builder", "r9": "repair"},
                         anatomy.agent_roles(state, verdicts))

    def test_a_seat_card_that_is_not_utf8_leaves_the_anatomy_readable(self) -> None:
        """BG1764 AC1, a seat card that is not valid UTF-8 beside a valid one. MUTANTS: the
        failed read left to raise, or caught as OSError only (the command exits 1 on the
        UnicodeDecodeError); the seats then read as the shipped three only, losing the valid
        `security` card beside the bad one; the card's warning printed into stdout's JSON, or
        not at all. Each moves the exit, the parse or a row or line asserted."""
        ws = self._session()
        critic = meter._live("critic")
        critic.record_verdict(ws.root, "US0103", "APPROVE", reviewer="agent-q0 (security)",
                              author="agent-zz")
        critic.record_verdict(ws.root, "US0104", "APPROVE", reviewer="agent-a1 (qa)",
                              author="agent-zz")
        # the cards are written after the verdicts: critic's own recorder reads them too
        seats_dir = ws.root / "sdlc-studio" / "personas" / "seats"
        seats_dir.mkdir(parents=True, exist_ok=True)
        (seats_dir / "ren.md").write_bytes(b"# Ren\xe9e Smith - Legal\n\nNo role field.\n")
        (seats_dir / "security.md").write_text(
            "# Pat Doe - security\n\n<!-- role: security -->\n", encoding="utf-8")
        # the JSON form first: the bad card's warning is given once per process, so this run
        # is the one that carries it, on stderr and never inside the JSON on stdout
        rc, out, err = _cli_apart(ws, "--format", "json")
        self.assertEqual(0, rc, out + err)
        self.assertNotIn("Traceback", err)
        self.assertEqual(1, err.count(
            "seat card sdlc-studio/personas/seats/ren.md is not valid UTF-8"), err)
        got = {row["role"]: row for row in json.loads(out)["roles"]}
        self.assertEqual(["agent-a1", "agent-q0", "agent-q3", "agent-q4"],
                         got["reviewer"]["agent_ids"])
        rc, text = _cli(ws)
        self.assertEqual(0, rc, text)
        self.assertNotIn("Traceback", text)
        seats = meter._live("lib.cost_anatomy").project_seats(ws.root)
        self.assertEqual({"engineering", "qa", "product", "security"}, set(seats))

    def test_no_per_call_context_is_not_available(self) -> None:
        """AC4. MUTANTS: a missing context printed as 0, in the text or the JSON; a reading with
        no per-call records given a call count; a role with no calls given a context of 0. Each
        prints a 0 or a figure where `not available` is asserted."""
        anatomy = meter._live("lib.cost_anatomy")
        parts = meter._sum(meter.MAIN_1, meter.AGENT_A)
        reading = {"harness": "cursor", "tokens": meter._tokens(parts),
                   "priced": meter._priced(parts), "components": parts}
        got = anatomy.from_reading(reading)
        text = anatomy.render(got)
        for row in got["roles"]:
            self.assertIsNone(row["first_context"], row["role"])
            self.assertIsNone(row["avg_context"], row["role"])
        other = next(r for r in got["roles"] if r["role"] == "other")
        self.assertIsNone(other["calls"])
        self.assertEqual(meter._priced(parts), other["priced"])
        for line in text.splitlines():
            role = line.split(" ", 1)[0]
            if role in ("orchestrator", "builder", "reviewer", "repair", "other"):
                self.assertTrue(line.rstrip().endswith("not available  not available"), line)
        # a transcript whose usage records carry no message id gives no per-call context either
        ws = self.workspace(agents=False)
        ws.tx.main.write_text(_assistant(None, meter.MAIN_1, [{"type": "text"}]) + "\n"
                              + _assistant(None, MAIN_2, [{"type": "text"}]) + "\n",
                              encoding="utf-8")
        rc, out, err = _cli_apart(ws, "--format", "json")
        self.assertEqual(0, rc, out + err)
        orch = json.loads(out)["roles"][0]
        self.assertEqual(("orchestrator", None, None, None),
                         (orch["role"], orch["calls"], orch["first_context"], orch["avg_context"]))
        self.assertEqual(meter._priced(meter._sum(meter.MAIN_1, MAIN_2)), orch["priced"])
        rc, text = _cli(ws)
        orch_line = next(line for line in text.splitlines() if line.startswith("orchestrator"))
        self.assertTrue(orch_line.rstrip().endswith("not available  not available"), orch_line)

    def test_the_main_thread_start_context_is_named(self) -> None:
        """US1130 AC4. MUTANTS: the header line dropped; the start context read from the main
        thread's largest call, its last, its average, or the role table's first context averaged
        over every role's agents; the line printed below the table rather than in the header; a
        main thread with no per-call record given 0 rather than `not available`. The fixture's
        first main-thread call (MAIN_1) is neither its largest nor its last, so each moves it."""
        ws = self._session()
        main = (meter.MAIN_1, MAIN_2, MAIN_3, MAIN_4)
        first = _ctx(meter.MAIN_1)
        self.assertNotIn(first, (max(map(_ctx, main)), _ctx(main[-1]),
                                 sum(map(_ctx, main)) / len(main)))
        self.assertEqual(first, self._json(ws)["start_context"])
        rc, text = _cli(ws)
        self.assertEqual(0, rc, text)
        header = text.split("\n\n", 1)[0]
        line = next((ln for ln in header.splitlines() if "main thread start context" in ln), None)
        self.assertIsNotNone(line, header)
        self.assertIn(f"{first:,} tokens", line)
        self.assertIn("input + cache", line)
        got = meter._live("lib.cost_anatomy").from_reading(
            {"harness": "cursor", "components": meter._sum(meter.MAIN_1)})
        self.assertIsNone(got["start_context"])
        self.assertIn("main thread start context: not available",
                      meter._live("lib.cost_anatomy").render(got))
        # the transcript path too: a main thread whose usage records carry no message id
        ws = self.workspace(agents=False)
        ws.tx.main.write_text(_assistant(None, meter.MAIN_1, [{"type": "text"}]) + "\n",
                              encoding="utf-8")
        rc, out, err = _cli_apart(ws, "--format", "json")
        self.assertEqual(0, rc, out + err)
        self.assertIsNone(json.loads(out)["start_context"])
        rc, text = _cli(ws)
        self.assertIn("main thread start context: not available", text.split("\n\n", 1)[0])

    def test_a_subagent_over_its_start_budget_is_flagged(self) -> None:
        """US1132 AC4. MUTANTS: the flag comparing an agent's largest call (h5's), its last or its
        average (b7's) rather than its first; the budget a constant rather than
        `cost.agent_start_budget` read from the config (the override and the shipped default
        differ); the main thread flagged as a subagent; the flag line dropped from the text, or
        its start or budget left out; the key missing from config-defaults.yaml or undocumented."""
        ws = self._session()
        # h5 starts lean and grows past the budget; b7 starts over it and then shrinks
        ws.tx._append(ws.tx.subagents / "agent-h5.jsonl", [
            _assistant("msg_h5_1", H5_START, [_tool_use("t_h5", "Read", file_path="a.py")]),
            _result("t_h5", 10),
            _assistant("msg_h5_2", H5_LATER, [{"type": "text"}])])
        budget = 100_000
        self.assertGreater(_ctx(BUILD_X), budget)
        self.assertLess(max(_ctx(BUILD_Y), (_ctx(BUILD_X) + _ctx(BUILD_Y)) / 2), budget)
        self.assertLess(_ctx(H5_START), budget)
        self.assertGreater(_ctx(H5_LATER), budget)
        defaults = (meter.SCRIPTS.parent / "templates" / "config-defaults.yaml").read_text(encoding="utf-8")
        m = re.search(r"^cost:\n(?:  .*\n)*?  agent_start_budget: (\d+)", defaults, re.M)
        self.assertIsNotNone(m, "config-defaults.yaml ships no cost.agent_start_budget")
        shipped = int(m.group(1))
        self.assertNotEqual(budget, shipped)
        self.assertGreater(_ctx(meter.MAIN_1), shipped)  # the main thread starts over it
        got = self._json(ws)
        self.assertEqual(shipped, got["start_budget"])
        over = [o["agent"] for o in got["over_start_budget"]]
        self.assertIn("agent-b7", over)
        self.assertEqual([], [a for a in over if a in ("session", "agent-h5")], over)
        doc = (meter.SCRIPTS.parent / "reference-config.md").read_text(encoding="utf-8")
        self.assertIn("| `cost.agent_start_budget` |", doc)
        (ws.root / "sdlc-studio" / ".config.yaml").write_text(
            f"cost:\n  agent_start_budget: {budget}\n", encoding="utf-8")
        got = self._json(ws)
        self.assertEqual(budget, got["start_budget"])
        self.assertEqual([{"agent": "agent-b7", "role": "builder", "start": _ctx(BUILD_X)}],
                         got["over_start_budget"])
        rc, text = _cli(ws)
        self.assertEqual(0, rc, text)
        flagged = [ln for ln in text.splitlines() if "over the start budget" in ln]
        self.assertEqual(1, len(flagged), text)
        self.assertIn("agent-b7", flagged[0])
        self.assertIn(f"{_ctx(BUILD_X):,} tokens", flagged[0])
        self.assertIn(f"{budget:,}", flagged[0])

    def test_a_subagent_start_is_its_first_call_whatever_the_window(self) -> None:
        """US1132 AC4 under BG1254's window (round-1 REJECT). MUTANTS: a subagent's start read
        from its first call inside the open run's window rather than its transcript's first call
        (agent-lean, which started at 10,005 before the run and grew past the budget inside it,
        flagged; agent-heavy, which started at 125,005 before the run, missed); the window no
        longer deciding which subagents count (agent-gone, wholly before the run, flagged)."""
        ws = self._two_runs()
        start = meter._live("lib.sdlc_md").parse_iso8601(ws.state()["started_at"])
        before, inside = start - timedelta(minutes=10), start + timedelta(seconds=30)
        for name, calls in (("lean", ((LEAN_START, before), (HEAVY_START, inside))),
                            ("heavy", ((HEAVY_START, before), (LEAN_START, inside))),
                            ("gone", ((HEAVY_START, before),))):
            ws.tx._append(ws.tx.subagents / f"agent-{name}.jsonl", [
                _assistant(f"msg_{name}_{n}", usage, [{"type": "text"}], at=at)
                for n, (usage, at) in enumerate(calls)])
        budget = 100_000
        self.assertEqual((10_005, 125_005), (_ctx(LEAN_START), _ctx(HEAVY_START)))
        (ws.root / "sdlc-studio" / ".config.yaml").write_text(
            f"cost:\n  agent_start_budget: {budget}\n", encoding="utf-8")
        doc = self._json(ws)
        self.assertFalse(doc["window"]["whole_session"], doc["window"])
        self.assertEqual([("agent-b7", _ctx(BUILD_X)), ("agent-heavy", 125_005)],
                         sorted((o["agent"], o["start"]) for o in doc["over_start_budget"]))
        rc, text = _cli(ws)
        self.assertEqual(0, rc, text)
        flagged = [ln for ln in text.splitlines() if "over the start budget" in ln]
        self.assertEqual(2, len(flagged), text)
        self.assertTrue(any("agent-heavy" in ln and "125,005 tokens" in ln for ln in flagged))
        # the path beside: the whole session judges agent-gone too, at the same first calls
        rc, out, err = _cli_apart(ws, "--session", "--format", "json")
        self.assertEqual(0, rc, out + err)
        self.assertEqual([("agent-b7", _ctx(BUILD_X)), ("agent-gone", 125_005),
                          ("agent-heavy", 125_005)],
                         sorted((o["agent"], o["start"])
                                for o in json.loads(out)["over_start_budget"]))

    def test_a_subagent_with_no_per_call_record_reads_not_available(self) -> None:
        """US1132 AC4 (round-1 REJECT). MUTANTS: a subagent whose records carry no message id
        skipped silently, with no not-available line for it; the whole check reading "none
        started over the start budget" when no subagent can be judged; an id-less subagent
        counted as cleared or flagged."""
        ws = self._session()
        noid = ws.tx.subagents / "agent-n1.jsonl"
        ws.tx._append(noid, [_assistant(None, HEAVY_START, [{"type": "text"}])])
        (ws.root / "sdlc-studio" / ".config.yaml").write_text(
            "cost:\n  agent_start_budget: 100000\n", encoding="utf-8")
        doc = self._json(ws)
        self.assertEqual(["agent-b7"], [o["agent"] for o in doc["over_start_budget"]])
        self.assertEqual(["agent-n1"], [o["agent"] for o in doc["start_not_available"]])
        rc, text = _cli(ws)
        self.assertEqual(0, rc, text)

        def section(rendered: str) -> str:
            return rendered.split("Subagent starts", 1)[1].split("\n\n", 1)[0]
        named = [ln for ln in section(text).splitlines() if "agent-n1" in ln]
        self.assertEqual(1, len(named), text)
        self.assertIn("not available", named[0])
        self.assertNotIn("over the start budget", named[0])
        # no subagent can be judged: the whole check is not available, not "none started over"
        lib = meter._live("lib.cost_anatomy")
        got = lib.build(ws.tx.main, [noid], {}, budget=100_000)
        self.assertIsNone(got["over_start_budget"])
        self.assertEqual(["agent-n1"], [o["agent"] for o in got["start_not_available"]])
        whole = section(lib.render(got))
        self.assertIn("not available", whole)
        self.assertNotIn("none started", whole)
        self.assertNotIn("no budget is configured", whole)
        # the path beside: a harness total has no per-call record, whatever the budget
        total = section(lib.render(lib.from_reading(
            {"harness": "cursor", "components": meter._sum(meter.MAIN_1)})))
        self.assertIn("not available: no per-call record exists", total)
        self.assertNotIn("no budget is configured", total)


    def _two_runs(self):
        """BG1254. A session that worked before the open run, every record timestamped as the
        harness writes them. Before the run: the main thread's msg_pre_1 (MAIN_1, whose Bash
        output of 500,000 characters three later calls re-read) and msg_pre_2 (MAIN_4), stamped
        at the very second the run starts; agent-old (AGENT_A), wholly before; agent-x2's first
        call (STRAY_Q0). Inside it: the main thread's msg_in_1 (MAIN_2, with a 3,000-character
        Read output) and msg_in_2 (MAIN_3); b7, the run's builder (BUILD_X, BUILD_Y); agent-x2's
        second call (OWN_X1). The run opens between the two, its start fixed so msg_pre_2 sits on
        it, and its opening reading holds exactly the first part."""
        ws = self._timed("two-runs")
        sdlc_md = meter._live("lib.sdlc_md")
        start = datetime.now(timezone.utc).replace(microsecond=0) - timedelta(minutes=30)
        tx, before = ws.tx, start - timedelta(minutes=30)
        tx._append(tx.main, [
            _assistant("msg_pre_1", meter.MAIN_1,
                       [_tool_use("t_pre", "Bash", command="cat old.log")], at=before),
            _result("t_pre", 500_000, at=before + timedelta(seconds=1)),
            _assistant("msg_pre_2", MAIN_4, [{"type": "text"}], at=start)])
        tx._append(tx.subagents / "agent-old.jsonl",
                   [_assistant("msg_old", meter.AGENT_A, [{"type": "text"}], at=before)])
        tx._append(tx.subagents / "agent-x2.jsonl",
                   [_assistant("msg_x2_pre", STRAY_Q0, [{"type": "text"}], at=before)])
        with unittest.mock.patch.object(sdlc_md, "now_iso8601",
                                        return_value=start.strftime("%Y-%m-%dT%H:%M:%SZ")):
            ws.open()
        self.assertEqual(start, sdlc_md.parse_iso8601(ws.state()["started_at"]))

        def inside(n: int) -> datetime:
            return start + timedelta(seconds=5 + n)
        tx._append(tx.main, [
            _assistant("msg_in_1", MAIN_2, [_tool_use("t_in", "Read", file_path="src/a.py")],
                       at=inside(0)),
            _result("t_in", 3_000, at=inside(1)),
            _assistant("msg_in_2", MAIN_3, [{"type": "text"}], at=inside(2))])
        tx._append(tx.subagents / "agent-b7.jsonl", [
            _assistant("msg_b7_x", BUILD_X, [{"type": "text"}], at=inside(3)),
            _assistant("msg_b7_y", BUILD_Y, [{"type": "text"}], at=inside(4))])
        tx._append(tx.subagents / "agent-x2.jsonl",
                   [_assistant("msg_x2_in", OWN_X1, [{"type": "text"}], at=inside(5))])
        rc, out = ws.lane("return", "--units", "US0101", "--agent", "b7")
        self.assertEqual(0, rc, out)
        return ws

    def _figures(self, doc: dict, expected: dict[str, tuple[int, tuple]]) -> None:
        """Each role's agents, calls and priced, and the total, against `expected`: role ->
        (agents, the usages of its calls)."""
        got = {row["role"]: row for row in doc["roles"]}
        for role, (agents, usages) in expected.items():
            self.assertEqual((agents, len(usages)), (got[role]["agents"], got[role]["calls"]), role)
            self.assertEqual(meter._priced(meter._sum(*usages)) if usages else 0,
                             got[role]["priced"], role)
        every = [u for _a, us in expected.values() for u in us]
        self.assertEqual(meter._priced(meter._sum(*every)), doc["total"]["priced"])
        self.assertEqual(sum(a for a, _us in expected.values()), doc["total"]["agents"])

    def _header(self, ws, *argv: str) -> str:
        rc, text = _cli(ws, *argv)
        self.assertEqual(0, rc, text)
        return text.split("\n\n", 1)[0]

    def _orchestrator_at(self, name: str, before: int, inside: tuple[int, ...]):
        """An open run whose main thread made one call of `before` tokens of context before the
        run's start and one of each `inside` after it, every context cache read alone."""
        ws = self._timed(name)
        sdlc_md = meter._live("lib.sdlc_md")
        start = datetime.now(timezone.utc).replace(microsecond=0) - timedelta(minutes=30)
        ws.tx._append(ws.tx.main, [_assistant("msg_pre", _usage(0, 10, 0, 0, before),
                                              [{"type": "text"}], at=start - timedelta(minutes=5))])
        with unittest.mock.patch.object(sdlc_md, "now_iso8601",
                                        return_value=start.strftime("%Y-%m-%dT%H:%M:%SZ")):
            ws.open()
        ws.tx._append(ws.tx.main, [
            _assistant(f"msg_in_{n}", _usage(0, 10, 0, 0, ctx), [{"type": "text"}],
                       at=start + timedelta(seconds=5 + n)) for n, ctx in enumerate(inside)])
        return ws

    def test_an_orchestrator_averaging_over_150k_a_call_is_flagged(self) -> None:
        """US1149 AC4. MUTANTS: the flag compared with >= (an average of exactly 150,000 flagged);
        the threshold another figure; the flag read from the main thread's whole session rather
        than the run's window (each fixture's pre-run call moves the average across 150,000);
        from its largest call or its first; a missing average read as within, or flagged; the line
        dropped from the text, or printed before the role table; the JSON keys missing."""
        budget = 150_000
        anatomy = meter._live("lib.cost_anatomy")
        # over: 140,000 and 160,002 inside average 150,001; the 10,000 before the run would pull
        # a whole-session average to 103,334, and the largest call alone is 160,002
        over = self._json(self._orchestrator_at("over", 10_000, (140_000, 160_002)))
        orch = next(r for r in over["roles"] if r["role"] == "orchestrator")
        self.assertEqual(150_001, orch["avg_context"])
        self.assertEqual((budget, True), (over["orchestrator_context_budget"],
                                          over["orchestrator_over_context_budget"]))
        # exactly at: 140,000 and 160,000 inside; the 400,000 before the run would push a
        # whole-session average to 233,333, and the largest call alone is 160,000
        ws = self._orchestrator_at("at", 400_000, (140_000, 160_000))
        at = self._json(ws)
        self.assertEqual((budget, False), (at["orchestrator_context_budget"],
                                           at["orchestrator_over_context_budget"]))
        rc, text = _cli(ws)
        self.assertEqual(0, rc, text)
        lines = text.splitlines()
        total = next(n for n, ln in enumerate(lines) if ln.startswith("total "))
        flag = [n for n, ln in enumerate(lines) if "150,000" in ln and " a call" in ln]
        self.assertEqual(1, len(flag), text)
        self.assertGreater(flag[0], total, "the flag is not after the role table")
        # a reader taking each line that opens with a role name as a table row must not take it
        self.assertNotIn(lines[flag[0]].split()[0].lower(),
                         ("orchestrator", "builder", "reviewer", "repair", "other", "total"))
        self.assertIn("within 150,000", lines[flag[0]])
        self.assertNotIn("over", lines[flag[0]])
        rc, text = _cli(self._orchestrator_at("over-text", 10_000, (140_000, 160_002)))
        self.assertEqual(0, rc, text)
        line = next(ln for ln in text.splitlines() if "150,000" in ln and " a call" in ln)
        for part in ("150,001", "over", "sprint.py handoff", "sprint.py resume",
                     "wave boundary"):
            self.assertIn(part, line)
        roles = ("orchestrator", "builder", "reviewer", "repair", "other", "total")
        self.assertNotIn(line.split()[0].lower(), roles)
        # no per-call record: not available, neither within nor over
        got = anatomy.from_reading({"harness": "cursor", "components": meter._sum(meter.MAIN_1)})
        self.assertEqual((budget, None), (got["orchestrator_context_budget"],
                                          got["orchestrator_over_context_budget"]))
        line = next(ln for ln in anatomy.render(got).splitlines()
                    if "150,000" in ln and " a call" in ln)
        self.assertIn("not available", line)
        self.assertNotIn("within", line)
        self.assertNotIn(line.split()[0].lower(), roles)
        ws = self.workspace(agents=False)
        ws.tx.main.write_text(_assistant(None, meter.MAIN_1, [{"type": "text"}]) + "\n",
                              encoding="utf-8")
        self.assertIsNone(self._json(ws)["orchestrator_over_context_budget"])

    def test_the_anatomy_is_windowed_to_the_open_run(self) -> None:
        """BG1254 AC1. MUTANTS: `build` counting every record regardless of its timestamp; the
        window applied to the main thread alone, not the subagents (agent-old, agent-x2's first
        call); a subagent wholly before the run still counted as one of its agents; a tool output
        from before the run still named (t_pre's 1,500,000 would head the list); the window
        bounded at or before the start rather than after it; the header line dropped. The control:
        the meter's own delta over the run, its closing reading less its opening one."""
        ws = self._two_runs()
        state = ws.state()
        doc = self._json(ws)
        self._figures(doc, {"orchestrator": (1, (MAIN_2, MAIN_3)),
                            "builder": (1, (BUILD_X, BUILD_Y)), "reviewer": (0, ()),
                            "repair": (0, ()), "other": (1, (OWN_X1,))})
        other = next(row for row in doc["roles"] if row["role"] == "other")
        self.assertEqual(["agent-x2"], other["agent_ids"])
        self.assertEqual([("Read: src/a.py", 3_000, 1)],
                         [(o["producer"], o["size"], o["later_calls"]) for o in doc["outputs"]])
        self.assertEqual({"run_id": state["run_id"], "since": state["started_at"],
                          "whole_session": False, "reason": None}, doc["window"])
        # the start context stays the session's first call, which the window does not move
        self.assertEqual(_ctx(meter.MAIN_1), doc["start_context"])
        rs = meter._live("lib.run_state")
        self.assertIsNotNone(rs.stamp_tokens(ws.root, "close"))
        stamps = ws.state()[rs.TOKEN_STAMPS]
        self.assertEqual(stamps[-1]["priced"] - stamps[0]["priced"], doc["total"]["priced"])
        line = next((ln for ln in self._header(ws).splitlines() if "window:" in ln), "")
        self.assertIn(f"the open run {state['run_id']}", line)
        self.assertIn(f"after its start {state['started_at']}", line)

    def test_the_session_flag_reads_the_whole_session(self) -> None:
        """BG1254 AC2. MUTANTS: `--session` ignored, so the window still applies; `--session`
        reading the run's window for the subagents; the header still naming the run. The control:
        the meter's own reading of the whole session."""
        ws = self._two_runs()
        rc, out, err = _cli_apart(ws, "--session", "--format", "json")
        self.assertEqual(0, rc, out + err)
        doc = json.loads(out)
        self._figures(doc, {"orchestrator": (1, (meter.MAIN_1, MAIN_4, MAIN_2, MAIN_3)),
                            "builder": (1, (BUILD_X, BUILD_Y)), "reviewer": (0, ()),
                            "repair": (0, ()),
                            "other": (2, (meter.AGENT_A, STRAY_Q0, OWN_X1))})
        self.assertEqual(meter._live("lib.run_state").claude_tokens(ws.root)["priced"],
                         doc["total"]["priced"])
        self.assertEqual(("Bash: cat old.log", 500_000, 3),
                         tuple(doc["outputs"][0][k] for k in ("producer", "size", "later_calls")))
        self.assertEqual({"run_id": None, "since": None, "whole_session": True,
                          "reason": "--session names the whole session"}, doc["window"])
        line = next((ln for ln in self._header(ws, "--session").splitlines() if "window:" in ln),
                    "")
        self.assertIn("the whole session", line)
        self.assertIn("--session", line)
        self.assertNotIn(ws.state()["run_id"], line)

    def test_with_no_open_run_the_session_is_named_not_zeroed(self) -> None:
        """BG1254 AC3. MUTANTS: a window with no start defaulting to nothing, which prints a zero
        anatomy; a closed run's start still taken as the window; a header that does not say no
        run is open; a usage record with no timestamp dropped from a windowed read rather than
        the whole session read and named; a harness reading given no window. The control: the
        meter's own reading of the whole session, which is not zero."""
        rs = meter._live("lib.run_state")

        def closed():
            ws = self._two_runs()
            rs.close_run(ws.root, rs.GOAL_REACHED)
            self.assertFalse(rs.is_open(ws.root), "premise: the run is closed")
            return ws, {"orchestrator": (1, (meter.MAIN_1, MAIN_4, MAIN_2, MAIN_3)),
                        "builder": (1, (BUILD_X, BUILD_Y)),
                        "other": (2, (meter.AGENT_A, STRAY_Q0, OWN_X1))}

        def never():
            ws = self._timed("never-opened")   # points the meter at its own transcripts
            ws.tx._append(ws.tx.main, [
                _assistant("msg_n1", meter.MAIN_1, [{"type": "text"}],
                           at=datetime.now(timezone.utc) - timedelta(hours=2))])
            self.assertEqual({}, ws.state(), "premise: no run was ever opened")
            return ws, {"orchestrator": (1, (meter.MAIN_1,))}

        for make in (closed, never):
            case, expected = make()
            doc = self._json(case)
            self.assertNotEqual(0, doc["total"]["priced"])
            self.assertEqual(rs.claude_tokens(case.root)["priced"], doc["total"]["priced"])
            self._figures(doc, {r: expected.get(r, (0, ())) for r in
                                ("orchestrator", "builder", "reviewer", "repair", "other")})
            self.assertEqual({"run_id": None, "since": None, "whole_session": True,
                              "reason": "no run is open"}, doc["window"])
            line = next((ln for ln in self._header(case).splitlines() if "window:" in ln), "")
            self.assertIn("the whole session", line)
            self.assertIn("no run is open", line)
        # an open run over usage records that carry no timestamp reads the whole session, and
        # says why, rather than dropping the records it cannot place
        doc = self._json(self._session())
        self.assertTrue(doc["window"]["whole_session"])
        self.assertIn("no timestamp", doc["window"]["reason"])
        self.assertNotEqual(0, doc["total"]["priced"])
        anatomy = meter._live("lib.cost_anatomy")
        got = anatomy.from_reading({"harness": "cursor", "components": meter._sum(meter.MAIN_1)})
        self.assertTrue(got["window"]["whole_session"])
        self.assertIn("window: the whole session", anatomy.render(got))

    def test_a_partly_priced_role_is_marked_partial_and_the_total_carries_the_mark(self) -> None:
        """A role holding one model the price table prices and one it does not shows the priced
        dollars marked partial (`$x.xx+`), in the role table and in the spend-by-model block,
        and the total row's dollars cell sums the priced dollars with the same mark rather than
        reading blank. The path beside: a wholly priced role carries no mark. MUTANTS: the mark
        dropped from the role cell; the total cell left blank; the total marked when nothing is
        unpriced."""
        anatomy = meter._live("lib.cost_anatomy")
        table, error = meter._live("lib.run_state").price_table(None)
        self.assertIsNone(error)
        known = sorted(m for m, p in table.models.items() if p.long_context is None
                       and p.from_prompt_tokens is None)[0]
        price = table.models[known]
        comps = meter._sum(meter.MAIN_1)
        # the expected dollars, formed here from the table's own per-million prices
        want = sum(comps[c] * getattr(price, c) for c in comps) / 1_000_000
        cell = f"${want:,.2f}"

        def cells(got: dict) -> dict[str, str]:
            text = anatomy.render(got)
            return {ln.split()[0]: ln.split()[1] for ln in text.splitlines()
                    if ln.split()[:1] in (["other"], ["total"])}, text

        partly = anatomy.from_reading({"harness": "cursor", "components": comps, "by_model": {
            known: comps, "no-such-model-in-any-table": comps}}, table)
        got, text = cells(partly)
        self.assertEqual(cell + "+", got["other"], text)
        self.assertEqual(cell + "+", got["total"], text)
        self.assertIn(f"dollars of other: {cell}+", text)
        whole = anatomy.from_reading({"harness": "cursor", "components": comps,
                                      "by_model": {known: comps}}, table)
        got, text = cells(whole)
        self.assertEqual(cell, got["other"], text)
        self.assertEqual(cell, got["total"], text)


class HandedOverRunTests(sessions._Store):
    """US1390: a run handed over twice is priced over every session its stamps name."""

    def test_every_session_the_run_names_is_priced_once(self) -> None:
        """MUTANTS: only the newest session read; a session's records after its last stamp, or
        before the run, counted; `--session` widened to the run; a gone transcript passed over
        in silence; the report naming no other session."""
        first, second, third = (sessions.SESSION_A, sessions.SESSION_B, sessions.SESSION_C)
        self.handed_over()
        # after A's last reading, so no part of the run's total: the run had moved on
        time.sleep(0.02)
        self.says(first, "msg_late", sessions.STRANGER)
        self.running(third)
        self.says(third, "msg_third", sessions.THIRD)
        meter._Transcripts._append(
            self.own / third / "subagents" / "agent-s1.jsonl", meter._Transcripts._records(
                "msg_agent", sessions.BEFORE,
                datetime.now(timezone.utc) - timedelta(milliseconds=2), "/elsewhere"))
        self.stamp()
        ran = meter._sum(sessions.FIRST, sessions.SECOND, sessions.THIRD, sessions.BEFORE)
        total = self.total()
        self.assertEqual(ran, total["components"], "premise: the run's own total")
        got = self.anatomy()
        self.assertEqual(ran, got["total"]["components"])
        self.assertEqual(total["priced"], got["total"]["priced"])
        rows = {r["role"]: r for r in got["roles"]}
        self.assertNotIn("difference", rows)
        self.assertEqual(3, rows["orchestrator"]["agents"])
        self.assertEqual(meter._parts(sessions.BEFORE), rows["other"]["components"])
        self.assertEqual([], got["missing_sessions"])
        alone = json.loads(self.cost("--session", "--format", "json"))
        self.assertEqual(meter._sum(sessions.THIRD, sessions.BEFORE),
                         alone["total"]["components"])
        self.assertEqual([], alone["other_sessions"])
        self.rs.stamp_cost_roles(self.ws.root)
        figure = self.section("cost_roles")["figures"]["roles_session"]["value"]
        self.assertIn(f"also the run's sessions {first}, {second}", figure)
        (self.own / f"{first}.jsonl").unlink()
        gone = self.anatomy()
        self.assertEqual([first], gone["missing_sessions"])
        self.assertEqual(ran, gone["total"]["components"])
        rows = {r["role"]: r for r in gone["roles"]}
        self.assertEqual(meter._parts(sessions.FIRST), rows[f"gone {first}"]["components"])
        said = self.cost()
        self.assertIn(f"counted as their stamps recorded, a row each: {first}", said)
        self.assertNotIn("left out, so their spend", said)
        self.rs.stamp_cost_roles(self.ws.root)
        figure = self.section("cost_roles")["figures"]["roles_session"]["value"]
        self.assertIn(f"gone, counted as their stamps recorded: {first}", figure)
        self.assertNotIn("gone and left out", figure)


class ForkedSessionTests(sessions._Store):
    """BG2254: the cost view counts a copied call once and says how many it left out."""

    def test_the_coverage_line_counts_the_copies(self) -> None:
        """MUTANTS: the copies left out in silence; a copy from before the run, or a synthetic
        record, counted; a line printed where nothing was copied; the copy left as a
        difference."""
        self.handed_over()
        parent = self.own / f"{sessions.SESSION_A}.jsonl"
        self.says(sessions.SESSION_A, "msg_synthetic", meter._usage(0, 0, 0, 0, 0))
        self.assertNotIn("copied", self.cost())
        self.running(sessions.SESSION_A)
        self.stamp()
        (self.own / f"{sessions.SESSION_C}.jsonl").write_bytes(parent.read_bytes())
        self.running(sessions.SESSION_C)
        self.says(sessions.SESSION_C, "msg_third", sessions.THIRD)
        self.stamp()
        self.assertIn("1 copied call(s) left out", self.cost())
        got = self.anatomy()
        self.assertEqual(1, got["copies_left_out"])
        ran = meter._sum(sessions.FIRST, sessions.SECOND, sessions.THIRD)
        self.assertEqual(ran, got["total"]["components"])
        self.assertNotIn("difference", [r["role"] for r in got["roles"]])
        self.assertNotIn("copied", self.cost("--session"))

    def test_another_harness_is_a_row_of_its_own_and_not_a_difference(self) -> None:
        self.handed_over()
        state = self.ws.state()
        for tokens, at in ((100, "open"), (150, "report")):
            parts = dict.fromkeys(self.rs.TOKEN_COMPONENTS, 0) | {"input": tokens}
            state[self.rs.TOKEN_STAMPS].append(
                {"harness": "codex", "source": "rollout-1", "kind": at, "tokens": tokens,
                 "priced": tokens, "components": parts, "meter": self.rs.METER_BASIS,
                 "at": self.ws.state()["started_at"]})
        self.rs.write(self.ws.root, state)
        rows = {r["role"]: r["components"] for r in self.anatomy()["roles"]}
        self.assertEqual(50, rows["harness codex"]["input"])
        self.assertNotIn("difference", rows)


class ReconciledRunTests(sessions._Store):
    """US1390: the anatomy's rows sum to the run's total, whatever became of each session."""

    def agree(self) -> dict:
        got, total = self.anatomy(), self.rs.run_token_total(self.ws.state())
        for c in self.rs.TOKEN_COMPONENTS:
            self.assertEqual(total["components"][c],
                             sum(r["components"][c] for r in got["roles"]), c)
        self.assertEqual(total["priced"], got["total"]["priced"])
        return got

    def rows(self, got: dict) -> dict:
        return {r["role"]: r["components"] for r in got["roles"] if any(r["components"].values())}

    def test_a_session_whose_main_transcript_is_skipped_keeps_its_subagents(self) -> None:
        """A's main transcript holds nothing between the run's start and its last reading, its
        subagent's file does: the subagent stays A's, and its spend is in one row. MUTANT: the
        session set after a transcript with no records is passed over, so the subagent is booked
        to the session before it and carried forward again."""
        first, second = sessions.SESSION_A, sessions.SESSION_B
        self.says(first, "msg_before", sessions.BEFORE, self.earlier())
        self.running(first)
        self.open()
        self.says(first, "msg_first", sessions.FIRST)
        meter._Transcripts._append(
            self.own / first / "subagents" / "agent-s1.jsonl", meter._Transcripts._records(
                "msg_agent", sessions.STRANGER,
                datetime.now(timezone.utc) - timedelta(milliseconds=2), "/elsewhere"))
        self.stamp()
        time.sleep(0.02)
        self.running(second)
        self.says(second, "msg_second", sessions.SECOND)
        self.stamp()
        whole = self.agree()
        (self.own / f"{first}.jsonl").write_text("", encoding="utf-8")
        self.says(first, "msg_tail", sessions.THIRD)     # after A's last reading
        self.stamp()
        got = self.agree()
        self.assertNotIn("difference", self.rows(got))
        self.assertEqual(meter._parts(sessions.FIRST), self.rows(got)["carried forward"])
        self.assertEqual(whole["model_total"], got["model_total"], "priced once, in dollars too")

    def shortened(self, session: str, keep: str) -> None:
        path = self.own / f"{session}.jsonl"
        kept = [ln for ln in path.read_text(encoding="utf-8").splitlines() if f'"{keep}"' in ln]
        path.write_text("".join(f"{ln}\n" for ln in kept), encoding="utf-8")

    def test_what_another_session_lost_is_carried_and_a_gone_one_is_named(self) -> None:
        """MUTANTS: the carried row only for the current session's loss; a gone session's
        figure folded into it."""
        first, second = sessions.SESSION_A, sessions.SESSION_B
        self.handed_over()
        self.shortened(first, "nothing")
        self.stamp()
        got = self.agree()
        self.assertEqual(meter._parts(sessions.FIRST), self.rows(got)["carried forward"])
        self.shortened(second, "nothing")
        self.says(second, "msg_after", sessions.THIRD)
        self.stamp()
        (self.own / f"{first}.jsonl").unlink()
        self.stamp()
        rows = self.rows(self.agree())
        self.assertEqual(meter._parts(sessions.FIRST), rows[f"gone {first}"])
        self.assertEqual(meter._parts(sessions.SECOND), rows["carried forward"])
        self.assertNotIn("difference", rows)

    def test_records_in_no_stamped_span_are_a_difference_below_nothing(self) -> None:
        """MUTANT: only a positive difference given a row."""
        self.says(sessions.SESSION_A, "msg_before", sessions.BEFORE, self.earlier())
        self.running(sessions.SESSION_A)
        self.open()
        self.says(sessions.SESSION_A, "msg_first", sessions.FIRST)
        self.running(sessions.SESSION_B)
        self.says(sessions.SESSION_B, "msg_second", sessions.SECOND)
        self.stamp()
        self.says(sessions.SESSION_A, "msg_third", sessions.THIRD)
        self.running(sessions.SESSION_A)
        self.stamp()
        state = self.ws.state()
        state[self.rs.TOKEN_STAMPS] = [s for s in state[self.rs.TOKEN_STAMPS]
                                       if Path(s["source"]).stem != sessions.SESSION_B
                                       or s["kind"] == "report"]
        self.rs.write(self.ws.root, state)
        self.running(sessions.SESSION_A)
        rows = self.rows(self.agree())
        self.assertLess(rows["difference"]["input"], 0)
        self.cost()  # a row below nothing still renders

    def test_what_is_written_while_the_anatomy_is_built_is_in_neither(self) -> None:
        """MUTANT: the current session read past the reading the total was taken at."""
        self.handed_over()
        real = self.rs._stamp  # noqa: SLF001

        def then_more(*args, **kwargs):
            got = real(*args, **kwargs)
            time.sleep(0.02)
            self.says(sessions.SESSION_B, "msg_meanwhile", sessions.THIRD,
                      datetime.now(timezone.utc))
            return got

        with unittest.mock.patch.object(self.rs, "_stamp", then_more):
            got = self.anatomy()
        self.assertEqual(meter._sum(sessions.FIRST, sessions.SECOND), got["total"]["components"])
        self.assertNotIn("difference", self.rows(got))

    def test_a_tool_output_after_another_sessions_last_reading_is_out(self) -> None:
        """MUTANTS: another session's outputs read past its last reading; its main thread
        named as the current one's."""
        self.handed_over()
        path = self.own / f"{sessions.SESSION_A}.jsonl"

        def output(tool: str, at: datetime) -> None:
            stamp = at.isoformat().replace("+00:00", "Z")
            with path.open("a", encoding="utf-8") as fh:
                for rec in (
                        {"type": "assistant", "message": {"content": [
                            {"type": "tool_use", "id": tool, "name": tool, "input": {}}]}},
                        {"type": "user", "message": {"content": [
                            {"type": "tool_result", "tool_use_id": tool,
                             "content": "x" * 100}]}},
                        {"type": "assistant", "message": {"id": f"{tool}-m", "usage":
                                                          sessions._usage(1, 1, 0, 0, 0),
                                                          "content": []}}):
                    fh.write(json.dumps({**rec, "timestamp": stamp, "sessionId": "x"}) + "\n")

        time.sleep(0.02)
        output("Early", datetime.now(timezone.utc))
        self.running(sessions.SESSION_A)
        self.stamp()
        time.sleep(0.02)
        output("Late", datetime.now(timezone.utc))
        self.running(sessions.SESSION_B)
        self.stamp()
        outputs = self.anatomy()["outputs"]
        self.assertEqual(["Early"], [o["producer"] for o in outputs])
        self.assertEqual(sessions.SESSION_A, outputs[0]["agent"])

    def test_a_window_that_cannot_be_applied_reads_the_current_session_alone(self) -> None:
        """MUTANT: the run's other sessions read whole when no window places their records."""
        self.handed_over()
        path = self.own / f"{sessions.SESSION_B}.jsonl"
        rec = json.loads(path.read_text(encoding="utf-8").splitlines()[0])
        rec.pop("timestamp")
        rec["message"]["id"] = "msg_untimed"
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec) + "\n")
        got = self.anatomy()
        self.assertTrue(got["window"]["whole_session"])
        self.assertEqual(1, next(r for r in got["roles"]
                                 if r["role"] == "orchestrator")["agents"])

    def test_runs_of_one_to_three_sessions_reconcile(self) -> None:
        """Each session whole, written on, shortened or gone, handed over in any order: the
        rows sum to the run's total, which holds each stamped message once, and a total that
        misses anything says so."""
        ids = (sessions.SESSION_A, sessions.SESSION_B, sessions.SESSION_C)
        states = ("whole", "on", "short", "gone")
        every = [(order, fates) for n in (1, 2, 3)
                 for order in [*itertools.permutations(ids[:n]),
                               *([(*ids[:n], ids[0])] if n > 1 else [])]
                 for fates in itertools.product(states, repeat=n)
                 if fates[ids.index(order[-1])] != "gone"]
        cases = [c for c in every if len(c[1]) == 1] + random.Random(7).sample(
            [c for c in every if len(c[1]) > 1], 30)
        for order, fates in cases:
            with self.subTest(order=[x[0] for x in order], fates=fates):
                self.doCleanups()
                self.setUp()
                ran = self.run_of(order)
                for sid, fate in zip(ids, fates):
                    if fate == "gone":
                        (self.own / f"{sid}.jsonl").unlink()
                    elif fate != "whole":
                        time.sleep(0.02)
                        self.says(sid, f"tail-{sid}", sessions.STRANGER)
                        if fate == "short":
                            self.shortened(sid, f"tail-{sid}")
                self.stamp()
                current = order[-1]
                said = dict(zip(ids, fates))
                if said[current] != "whole":  # its own later records are counted now
                    ran.append(sessions.STRANGER)
                got = self.agree()
                total = self.rs.run_token_total(self.ws.state())
                self.assertEqual(meter._sum(*ran), total["components"])
                self.assertNotIn("difference", self.rows(got))
                missed = [sid for sid, fate in said.items()
                          if fate == "gone" or (fate != "whole" and sid != current)]
                if missed or said[current] == "short":
                    for sid in missed or [current]:
                        self.assertIn(sid, total["floor"])
                else:
                    self.assertIsNone(total["floor"])

    def run_of(self, order) -> list:
        """An open run stamped by each session of `order` in turn; the usages it spent."""
        ran = []
        for n, sid in enumerate(order):
            if not (self.own / f"{sid}.jsonl").exists():
                self.says(sid, f"before-{sid}", sessions.BEFORE, self.earlier())
            self.running(sid)
            if n == 0:
                self.open()
            time.sleep(0.005)
            usage = sessions._usage(10 + n, 100 + n, 0, 1_000, 10_000)
            self.says(sid, f"msg-{n}", usage, datetime.now(timezone.utc))
            ran.append(usage)
            self.stamp()
        return ran

if __name__ == "__main__":
    unittest.main()
